const settings = require('./config/settings');
const { hashPassword } = require('./utils/security');
const CacheStore = require('./utils/cache');

const config = {
    dbUser: process.env.DB_USER || 'local_user',
    dbPass: process.env.DB_PASS || '',
    paymentGatewayKey: settings.paymentGatewayKey,
    smtpUser: process.env.SMTP_USER || '',
    port: settings.port
};

const cache = new CacheStore();
let globalCache = {};
let totalRevenue = 0;

function logAndCache(key, data) {
    cache.set(key, data);
    globalCache[key] = data;
}

function badCrypto(pwd) {
    return hashPassword(pwd);
}

module.exports = { config, logAndCache, badCrypto, globalCache, totalRevenue };
