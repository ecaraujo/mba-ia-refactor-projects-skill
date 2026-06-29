class ReportController {
  constructor({ courses, enrollments, users, payments }) {
    this.courses = courses;
    this.enrollments = enrollments;
    this.users = users;
    this.payments = payments;
  }

  async financialReport() {
    const report = [];
    const courses = await this.courses.findAll();
    for (const course of courses) {
      const courseData = { course: course.title, revenue: 0, students: [] };
      const enrollments = await this.enrollments.findByCourse(course.id);
      for (const enrollment of enrollments) {
        const user = await this.users.findById(enrollment.user_id);
        const payment = await this.payments.findByEnrollment(enrollment.id);
        if (payment && payment.status === 'PAID') {
          courseData.revenue += payment.amount;
        }
        courseData.students.push({
          student: user ? user.name : 'Unknown',
          paid: payment ? payment.amount : 0
        });
      }
      report.push(courseData);
    }
    return report;
  }
}

module.exports = ReportController;

