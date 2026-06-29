class CheckoutController {
  constructor({ database, users, courses, enrollments, payments, auditLogs, paymentService, cache }) {
    this.database = database;
    this.users = users;
    this.courses = courses;
    this.enrollments = enrollments;
    this.payments = payments;
    this.auditLogs = auditLogs;
    this.paymentService = paymentService;
    this.cache = cache;
  }

  async checkout(payload) {
    const name = payload.usr;
    const email = payload.eml;
    const password = payload.pwd;
    const courseId = payload.c_id;
    const card = payload.card;

    if (!name || !email || !courseId || !card) {
      const error = new Error('Bad Request');
      error.statusCode = 400;
      error.publicMessage = 'Bad Request';
      throw error;
    }

    const course = await this.courses.findActiveById(courseId);
    if (!course) {
      const error = new Error('Curso não encontrado');
      error.statusCode = 404;
      error.publicMessage = 'Curso não encontrado';
      throw error;
    }

    let user = await this.users.findByEmail(email);
    const status = this.paymentService.authorize(card);
    if (status === 'DENIED') {
      const error = new Error('Pagamento recusado');
      error.statusCode = 400;
      error.publicMessage = 'Pagamento recusado';
      throw error;
    }

    return this.database.transaction(async () => {
      let userId = user && user.id;
      if (!userId) {
        userId = await this.users.create({ name, email, password });
      }

      const enrollmentId = await this.enrollments.create(userId, courseId);
      await this.payments.create(enrollmentId, course.price, status);
      await this.auditLogs.create(`Checkout curso ${courseId} por ${userId}`);
      this.cache.set(`last_checkout_${userId}`, course.title);
      return { msg: 'Sucesso', enrollment_id: enrollmentId };
    });
  }
}

module.exports = CheckoutController;

