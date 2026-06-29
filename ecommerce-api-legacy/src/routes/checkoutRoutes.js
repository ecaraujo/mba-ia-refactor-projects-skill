const express = require('express');

function createCheckoutRoutes(controller) {
  const router = express.Router();
  router.post('/api/checkout', async (req, res, next) => {
    try {
      const result = await controller.checkout(req.body);
      res.status(200).json(result);
    } catch (error) {
      next(error);
    }
  });
  return router;
}

module.exports = createCheckoutRoutes;

