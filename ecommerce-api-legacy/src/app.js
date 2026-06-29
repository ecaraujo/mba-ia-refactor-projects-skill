const express = require('express');
const settings = require('./config/settings');
const createContainer = require('./container');
const createCheckoutRoutes = require('./routes/checkoutRoutes');
const createAdminRoutes = require('./routes/adminRoutes');
const createUserRoutes = require('./routes/userRoutes');
const createAdminAuth = require('./middlewares/adminAuth');
const errorHandler = require('./middlewares/errorHandler');

const app = express();
app.use(express.json());

const container = createContainer();
const adminAuth = createAdminAuth(settings.adminToken);
app.locals.container = container;
app.use(createCheckoutRoutes(container.checkoutController));
app.use(createAdminRoutes(container.reportController, adminAuth));
app.use(createUserRoutes(container.userController, adminAuth));
app.use(errorHandler);

async function start() {
  await container.database.init();
  return app.listen(settings.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${settings.port}...`);
  });
}

if (require.main === module) {
  start().catch((error) => {
    console.error('Falha ao iniciar aplicação', error);
    process.exit(1);
  });
}

module.exports = { app, start };
