const express = require('express');

function createUserRoutes(controller, adminAuth) {
  const router = express.Router();
  router.delete('/api/users/:id', adminAuth, async (req, res, next) => {
    try {
      res.send(await controller.deleteUser(req.params.id));
    } catch (error) {
      next(error);
    }
  });
  return router;
}

module.exports = createUserRoutes;
