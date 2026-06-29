function errorHandler(error, _req, res, _next) {
  console.error(error);
  const status = error.statusCode || 500;
  if (error.publicMessage) {
    return res.status(status).send(error.publicMessage);
  }
  return res.status(status).json({
    error: {
      code: error.code || 'INTERNAL_ERROR',
      message: status === 500 ? 'Internal server error' : error.message
    }
  });
}

module.exports = errorHandler;

