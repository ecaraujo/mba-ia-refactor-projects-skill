# MVC Architecture Guidelines

The target architecture is MVC adapted to API projects. For APIs, "View" usually means route declarations, request/response mapping, serializers, or HTTP adapters rather than HTML templates.

## Core responsibilities

### Model
Owns domain data, persistence, and data access abstractions.

Allowed:
- Entity/data structures.
- Repository/data access methods.
- SQL or ORM queries.
- Persistence mapping.
- Domain-level invariants that do not depend on HTTP.

Not allowed:
- HTTP request/response objects.
- Route decorators.
- Framework-specific response formatting.

### View / Routes
Owns HTTP route binding and protocol adaptation.

Allowed:
- URL path and HTTP method declarations.
- Read request body/query/path params.
- Call controller method.
- Convert controller result into HTTP response.
- Apply route-level middleware.

Not allowed:
- SQL queries.
- Complex business rules.
- Multi-step workflows.
- Direct mutation of database state except through controller/model abstraction.

### Controller
Owns application flow for a use case.

Allowed:
- Orchestrate models/repositories/services.
- Apply business workflow decisions.
- Coordinate validation result and model calls.
- Return framework-neutral result structures when possible.

Not allowed:
- Route declarations.
- Raw SQL in large projects; use model/repository.
- Hardcoded secrets/config.

### Config
Owns environment and runtime configuration.

Allowed:
- Read environment variables.
- Provide defaults for non-sensitive local values.
- Centralize DB URL, port, debug mode, secret references.

Not allowed:
- Business logic.
- Request handling.

### Middleware / Error Handling
Owns cross-cutting HTTP concerns.

Allowed:
- Central error handling.
- Auth middleware when present.
- CORS, logging, request ID.
- Standard error payload mapping.

## Recommended Python/Flask structure

```text
src/
├── app.py                  # composition root / create_app
├── config/
│   └── settings.py
├── controllers/
│   ├── product_controller.py
│   ├── order_controller.py
│   └── user_controller.py
├── models/
│   ├── product_model.py
│   ├── order_model.py
│   └── user_model.py
├── routes/
│   ├── product_routes.py
│   ├── order_routes.py
│   └── user_routes.py
├── middlewares/
│   └── error_handler.py
└── utils/
    └── validators.py
```

Compatibility option for small projects:

```text
app.py                    # imports create_app from src.app or remains bootstrap
src/
└── ...
```

## Recommended Node.js/Express structure

```text
src/
├── app.js                 # Express composition root
├── server.js              # optional listener/bootstrap
├── config/
│   └── settings.js
├── controllers/
│   ├── productController.js
│   ├── checkoutController.js
│   └── userController.js
├── models/
│   ├── productModel.js
│   ├── orderModel.js
│   └── userModel.js
├── routes/
│   ├── productRoutes.js
│   ├── checkoutRoutes.js
│   └── userRoutes.js
├── middlewares/
│   └── errorHandler.js
└── utils/
    └── validators.js
```

## API compatibility rules

- Keep original paths and methods.
- Keep original status codes unless they are objectively wrong and the user approves correction.
- Keep response field names stable.
- Keep request field names stable.
- If internal names improve, map them at the boundary.
- Keep old entry point working when possible.

## Composition root rules

The composition root wires dependencies:
- config
- database
- repositories/models
- controllers
- routes
- middleware

Do not instantiate dependencies randomly inside routes.
