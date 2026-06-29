class CourseModel {
  constructor(database) {
    this.database = database;
  }

  findActiveById(id) {
    return this.database.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]);
  }

  findAll() {
    return this.database.all('SELECT * FROM courses');
  }
}

module.exports = CourseModel;

