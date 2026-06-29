const crypto = require('crypto');

function httpError(message, statusCode, code) {
  const error = new Error(message);
  error.statusCode = statusCode;
  error.code = code;
  return error;
}

function tokensMatch(expected, provided) {
  const expectedBuffer = Buffer.from(expected);
  const providedBuffer = Buffer.from(provided);
  return expectedBuffer.length === providedBuffer.length
    && crypto.timingSafeEqual(expectedBuffer, providedBuffer);
}

function createAdminAuth(expectedToken) {
  return function adminAuth(req, _res, next) {
    if (!expectedToken) {
      return next(httpError('Admin authentication is not configured', 503, 'ADMIN_AUTH_NOT_CONFIGURED'));
    }

    const providedToken = req.get('X-Admin-Token');
    if (!providedToken) {
      return next(httpError('Admin token is required', 401, 'ADMIN_TOKEN_REQUIRED'));
    }
    if (!tokensMatch(expectedToken, providedToken)) {
      return next(httpError('Admin token is invalid', 403, 'ADMIN_TOKEN_INVALID'));
    }
    return next();
  };
}

module.exports = createAdminAuth;
