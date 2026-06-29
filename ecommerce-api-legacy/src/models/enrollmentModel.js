class EnrollmentModel {
  constructor(database) {
    this.database = database;
  }

  async create(userId, courseId) {
    const result = await this.database.run(
      'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
      [userId, courseId]
    );
    return result.lastID;
  }

  findByCourse(courseId) {
    return this.database.all('SELECT * FROM enrollments WHERE course_id = ?', [courseId]);
  }
}

module.exports = EnrollmentModel;

