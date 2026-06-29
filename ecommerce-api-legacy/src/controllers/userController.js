class UserController {
  constructor({ users }) {
    this.users = users;
  }

  async deleteUser(id) {
    await this.users.deleteById(id);
    return 'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.';
  }
}

module.exports = UserController;

