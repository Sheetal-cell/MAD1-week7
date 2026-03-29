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

# ---------------- STUDENT ----------------
@app.route('/')
def index():
    return render_template('index.html', students=Student.query.all())

@app.route('/student/create', methods=['GET', 'POST'])
def create_student():
    if request.method == 'POST':
        roll = request.form['roll']
        if Student.query.filter_by(roll_number=roll).first():
            return render_template('error.html', msg="Student exists")
        
        s = Student(
            roll_number=roll,
            first_name=request.form['f_name'],
            last_name=request.form['l_name']
        )
        db.session.add(s)
        db.session.commit()
        return redirect('/')
    return render_template('create_student.html')

@app.route('/student/<int:id>')
def student_detail(id):
    student = Student.query.get(id)
    enrolls = Enrollment.query.filter_by(estudent_id=id).all()
    courses = [Course.query.get(e.ecourse_id) for e in enrolls]
    return render_template('student_detail.html', student=student, courses=courses)

@app.route('/student/<int:id>/delete')
def delete_student(id):
    Enrollment.query.filter_by(estudent_id=id).delete()
    Student.query.filter_by(student_id=id).delete()
    db.session.commit()
    return redirect('/')

@app.route('/student/<int:id>/update', methods=['GET', 'POST'])
def update_student(id):
    student = Student.query.get(id)
    courses = Course.query.all()

    if request.method == 'POST':
        student.first_name = request.form['f_name']
        student.last_name = request.form['l_name']
        cid = request.form['course']

        if cid and not Enrollment.query.filter_by(estudent_id=id, ecourse_id=cid).first():
            db.session.add(Enrollment(estudent_id=id, ecourse_id=cid))

        db.session.commit()
        return redirect('/')

    return render_template('update_student.html', student=student, courses=courses)

@app.route('/student/<int:sid>/withdraw/<int:cid>')
def withdraw(sid, cid):
    Enrollment.query.filter_by(estudent_id=sid, ecourse_id=cid).delete()
    db.session.commit()
    return redirect('/')

# ---------------- COURSES ----------------
@app.route('/courses')
def courses():
    return render_template('courses.html', courses=Course.query.all())

@app.route('/course/create', methods=['GET', 'POST'])
def create_course():
    if request.method == 'POST':
        code = request.form['code']
        if Course.query.filter_by(course_code=code).first():
            return render_template('error.html', msg="Course exists")

        c = Course(
            course_code=code,
            course_name=request.form['c_name'],
            course_description=request.form['desc']
        )
        db.session.add(c)
        db.session.commit()
        return redirect('/courses')
    return render_template('create_course.html')

@app.route('/course/<int:id>')
def course_detail(id):
    course = Course.query.get(id)
    enrolls = Enrollment.query.filter_by(ecourse_id=id).all()
    students = [Student.query.get(e.estudent_id) for e in enrolls]
    return render_template('course_detail.html', course=course, students=students)

@app.route('/course/<int:id>/delete')
def delete_course(id):
    Course.query.filter_by(course_id=id).delete()
    db.session.commit()
    return redirect('/')

@app.route('/course/<int:id>/update', methods=['GET', 'POST'])
def update_course(id):
    course = Course.query.get(id)
    if request.method == 'POST':
        course.course_name = request.form['c_name']
        course.course_description = request.form['desc']
        db.session.commit()
        return redirect('/courses')
    return render_template('update_course.html', course=course)

if __name__ == '__main__':
    app.run(debug=True)