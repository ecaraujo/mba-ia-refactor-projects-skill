class PaymentModel {
  constructor(database) {
    this.database = database;
  }

  create(enrollmentId, amount, status) {
    return this.database.run(
      'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
      [enrollmentId, amount, status]
    );
  }

  findByEnrollment(enrollmentId) {
    return this.database.get('SELECT amount, status FROM payments WHERE enrollment_id = ?', [enrollmentId]);
  }
}

module.exports = PaymentModel;

