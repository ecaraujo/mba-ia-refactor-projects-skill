# Refactoring Playbook

Use these transformations during Phase 3. Adapt examples to the detected language and framework.

## T-001 — Extract hardcoded configuration to config module

### Python before
```python
app.secret_key = "minha-chave-super-secreta-123"
DATABASE = "app.db"
```

### Python after
```python
# src/config/settings.py
import os

SECRET_KEY = os.getenv("SECRET_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app.db")
```

```python
# src/app.py
from src.config import settings
app.secret_key = settings.SECRET_KEY
```

### Node before
```js
const jwtSecret = 'super-secret';
const dbUrl = 'sqlite:app.db';
```

### Node after
```js
// src/config/settings.js
module.exports = {
  jwtSecret: process.env.JWT_SECRET,
  dbUrl: process.env.DATABASE_URL || 'sqlite:app.db'
};
```

## T-002 — Move SQL/data access from route to model/repository

### Python before
```python
@app.route('/products')
def list_products():
    rows = db.execute('SELECT * FROM products').fetchall()
    return jsonify([dict(row) for row in rows])
```

### Python after
```python
# src/models/product_model.py
def find_all(db):
    return db.execute('SELECT * FROM products').fetchall()
```

```python
# src/controllers/product_controller.py
from src.models import product_model

def list_products(db):
    return [dict(row) for row in product_model.find_all(db)]
```

```python
# src/routes/product_routes.py
@bp.get('/products')
def list_products_route():
    return jsonify(product_controller.list_products(get_db()))
```

## T-003 — Split God Module by domain and responsibility

Before:
```text
models.py
- product SQL
- user SQL
- order SQL
- validation
- route helpers
- price calculation
```

After:
```text
models/product_model.py
models/user_model.py
models/order_model.py
controllers/product_controller.py
controllers/order_controller.py
routes/product_routes.py
utils/validators.py
```

Rules:
- Split first by domain.
- Then split by responsibility.
- Keep public behavior stable.

## T-004 — Thin route, controller orchestration

### Express before
```js
app.post('/checkout', async (req, res) => {
  const user = users.find(u => u.id === req.body.userId);
  const items = req.body.items;
  let total = 0;
  for (const item of items) total += item.price * item.quantity;
  orders.push({ user, items, total });
  res.json({ total });
});
```

### Express after
```js
// routes/checkoutRoutes.js
router.post('/checkout', async (req, res, next) => {
  try {
    const result = await checkoutController.checkout(req.body);
    res.json(result);
  } catch (error) {
    next(error);
  }
});
```

```js
// controllers/checkoutController.js
async function checkout(payload) {
  const user = userModel.findById(payload.userId);
  const total = orderModel.calculateTotal(payload.items);
  const order = orderModel.create({ user, items: payload.items, total });
  return { total: order.total };
}
```

## T-005 — Replace unsafe SQL with parameterized query

### Python before
```python
query = f"SELECT * FROM users WHERE email = '{email}'"
user = db.execute(query).fetchone()
```

### Python after
```python
user = db.execute(
    "SELECT * FROM users WHERE email = ?",
    (email,)
).fetchone()
```

### Node before
```js
const sql = `SELECT * FROM users WHERE email = '${req.body.email}'`;
```

### Node after
```js
const user = db.prepare('SELECT * FROM users WHERE email = ?').get(email);
```

## T-006 — Add request validation boundary

### Before
```python
name = request.json['name']
price = request.json['price']
```

### After
```python
def validate_product_payload(payload):
    errors = []
    if not payload.get('name'):
        errors.append('name is required')
    if not isinstance(payload.get('price'), (int, float)):
        errors.append('price must be numeric')
    return errors
```

```python
payload = request.get_json(silent=True) or {}
errors = validate_product_payload(payload)
if errors:
    return jsonify({'error': {'code': 'VALIDATION_ERROR', 'messages': errors}}), 400
```

## T-007 — Centralize error handling

### Flask after
```python
# src/middlewares/error_handler.py
from flask import jsonify

class AppError(Exception):
    def __init__(self, message, status_code=400, code='APP_ERROR'):
        self.message = message
        self.status_code = status_code
        self.code = code


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({'error': {'code': error.code, 'message': error.message}}), error.status_code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        return jsonify({'error': {'code': 'INTERNAL_ERROR', 'message': 'Internal server error'}}), 500
```

### Express after
```js
// src/middlewares/errorHandler.js
function errorHandler(err, req, res, next) {
  const status = err.statusCode || 500;
  res.status(status).json({
    error: {
      code: err.code || 'INTERNAL_ERROR',
      message: status === 500 ? 'Internal server error' : err.message
    }
  });
}

module.exports = errorHandler;
```

## T-008 — Replace deprecated API usage

### Express before
```js
const bodyParser = require('body-parser');
app.use(bodyParser());
```

### Express after
```js
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
```

### Flask before
```python
from flask import _app_ctx_stack
```

### Flask after
```python
from flask import g, current_app
```

Rule:
- Confirm the installed dependency version before marking an API as deprecated.
- Document the migration path in the audit report.

## T-009 — Remove global mutable state through repository abstraction

### Before
```js
const orders = [];
let nextId = 1;
```

### After
```js
// src/models/orderModel.js
const orders = [];
let nextId = 1;

function create(order) {
  const newOrder = { id: nextId++, ...order };
  orders.push(newOrder);
  return newOrder;
}

module.exports = { create };
```

Note:
- For challenge/demo projects, an in-memory model is acceptable if there is no real DB.
- The improvement is isolating state behind a model boundary.

## T-010 — Preserve old entry point as compatibility bootstrap

### Python
```python
# app.py
from src.app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
```

### Node
```js
// src/app.js exports app
module.exports = app;
```

```js
// src/server.js starts server
const app = require('./app');
const { port } = require('./config/settings');
app.listen(port, () => console.log(`Server running on ${port}`));
```
