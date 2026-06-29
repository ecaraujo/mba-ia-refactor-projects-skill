const SqliteDatabase = require('./database/sqliteDatabase');
const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const PaymentService = require('./services/paymentService');
const CacheStore = require('./utils/cache');
const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');

function createContainer() {
  const database = new SqliteDatabase();
  const users = new UserModel(database);
  const courses = new CourseModel(database);
  const enrollments = new EnrollmentModel(database);
  const payments = new PaymentModel(database);
  const auditLogs = new AuditLogModel(database);
  const paymentService = new PaymentService();
  const cache = new CacheStore();

  return {
    database,
    checkoutController: new CheckoutController({
      database,
      users,
      courses,
      enrollments,
      payments,
      auditLogs,
      paymentService,
      cache
    }),
    reportController: new ReportController({ courses, enrollments, users, payments }),
    userController: new UserController({ users })
  };
}

module.exports = createContainer;

