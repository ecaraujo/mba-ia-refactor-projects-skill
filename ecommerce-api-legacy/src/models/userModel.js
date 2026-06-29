const { hashPassword } = require('../utils/security');

class UserModel {
  constructor(database) {
    this.database = database;
  }

  findByEmail(email) {
    return this.database.get('SELECT id, name, email, pass FROM users WHERE email = ?', [email]);
  }

  findById(id) {
    return this.database.get('SELECT id, name, email FROM users WHERE id = ?', [id]);
  }

  async create({ name, email, password }) {
    const result = await this.database.run(
      'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
      [name, email, hashPassword(password || '123456')]
    );
    return result.lastID;
  }

  deleteById(id) {
    return this.database.run('DELETE FROM users WHERE id = ?', [id]);
  }
}

module.exports = UserModel;

