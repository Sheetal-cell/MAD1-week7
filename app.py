from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///week7 database.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ----------------
class Student(db.Model):
    __tablename__ = 'student'
    student_id = db.Column(db.Integer, primary_key=True)
    roll_number = db.Column(db.String, unique=True, nullable=False)
    first_name = db.Column(db.String, nullable=False)
    last_name = db.Column(db.String)

class Course(db.Model):
    __tablename__ = 'course'
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String, unique=True, nullable=False)
    course_name = db.Column(db.String, nullable=False)
    course_description = db.Column(db.String)

class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    enrollment_id = db.Column(db.Integer, primary_key=True)
    estudent_id = db.Column(db.Integer, db.ForeignKey('student.student_id'), nullable=False)
    ecourse_id = db.Column(db.Integer, db.ForeignKey('course.course_id'), nullable=False)

# ---------------- STUDENT ROUTES ----------------
@app.route('/')
def index():
    students = Student.query.all()
    return render_template('index.html', students=students)

@app.route('/student/create', methods=['GET', 'POST'])
def create_student():
    if request.method == 'POST':
        roll = request.form['roll']
        f_name = request.form['f_name']
        l_name = request.form['l_name']

        if Student.query.filter_by(roll_number=roll).first():
            return render_template('error.html', msg="Student already exists")

        new_student = Student(
            roll_number=roll,
            first_name=f_name,
            last_name=l_name
        )
        db.session.add(new_student)
        db.session.commit()
        return redirect('/')

    return render_template('create_student.html')

@app.route('/student/<int:student_id>')
def student_detail(student_id):
    student = Student.query.get(student_id)
    enrollments = Enrollment.query.filter_by(estudent_id=student_id).all()

    courses = []
    for e in enrollments:
        course = Course.query.get(e.ecourse_id)
        courses.append(course)

    return render_template('student_detail.html', student=student, courses=courses)

@app.route('/student/<int:student_id>/delete')
def delete_student(student_id):
    Enrollment.query.filter_by(estudent_id=student_id).delete()
    Student.query.filter_by(student_id=student_id).delete()
    db.session.commit()
    return redirect('/')

@app.route('/student/<int:student_id>/update', methods=['GET', 'POST'])
def update_student(student_id):
    student = Student.query.get(student_id)
    courses = Course.query.all()

    if request.method == 'POST':
        student.first_name = request.form['f_name']
        student.last_name = request.form['l_name']
        course_id = request.form['course']

        if course_id:
            exists = Enrollment.query.filter_by(
                estudent_id=student_id,
                ecourse_id=course_id
            ).first()

            if not exists:
                new_enroll = Enrollment(
                    estudent_id=student_id,
                    ecourse_id=course_id
                )
                db.session.add(new_enroll)

        db.session.commit()
        return redirect('/')

    return render_template('update_student.html', student=student, courses=courses)

@app.route('/student/<int:student_id>/withdraw/<int:course_id>')
def withdraw(student_id, course_id):
    Enrollment.query.filter_by(
        estudent_id=student_id,
        ecourse_id=course_id
    ).delete()

    db.session.commit()
    return redirect('/')

# ---------------- COURSE ROUTES ----------------
@app.route('/courses')
def courses():
    courses = Course.query.all()
    return render_template('courses.html', courses=courses)

@app.route('/course/create', methods=['GET', 'POST'])
def create_course():
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['c_name']
        desc = request.form['desc']

        if Course.query.filter_by(course_code=code).first():
            return render_template('error.html', msg="Course already exists")

        new_course = Course(
            course_code=code,
            course_name=name,
            course_description=desc
        )
        db.session.add(new_course)
        db.session.commit()
        return redirect('/courses')

    return render_template('create_course.html')

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    course = Course.query.get(course_id)
    enrollments = Enrollment.query.filter_by(ecourse_id=course_id).all()

    students = []
    for e in enrollments:
        student = Student.query.get(e.estudent_id)
        students.append(student)

    return render_template('course_detail.html', course=course, students=students)

@app.route('/course/<int:course_id>/delete')
def delete_course(course_id):
    Course.query.filter_by(course_id=course_id).delete()
    db.session.commit()
    return redirect('/')

@app.route('/course/<int:course_id>/update', methods=['GET', 'POST'])
def update_course(course_id):
    course = Course.query.get(course_id)

    if request.method == 'POST':
        course.course_name = request.form['c_name']
        course.course_description = request.form['desc']
        db.session.commit()
        return redirect('/courses')

    return render_template('update_course.html', course=course)

# ---------------- RUN ----------------
if __name__ == '__main__':
   
    app.run(debug=True)