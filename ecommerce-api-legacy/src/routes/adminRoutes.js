const express = require('express');

function createAdminRoutes(controller, adminAuth) {
  const router = express.Router();
  router.get('/api/admin/financial-report', adminAuth, async (_req, res, next) => {
    try {
      res.json(await controller.financialReport());
    } catch (error) {
      next(error);
    }
  });
  return router;
}

module.exports = createAdminRoutes;
