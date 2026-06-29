module.exports = {
  port: Number(process.env.PORT || 3000),
  databaseUrl: process.env.DATABASE_URL || ':memory:',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || null,
  adminToken: process.env.ADMIN_TOKEN || ''
};
