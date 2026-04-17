from .database import db

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(10), unique=True)
    password = db.Column(db.String(50))

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Not Blacklisted")
    resume = db.Column(db.String(500))
    department = db.Column(db.String(50))
    about = db.Column(db.String(1000))
    applications = db.relationship("Application", backref="student")

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique = True)
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(50))
    website = db.Column(db.String(500))
    hr_contact = db.Column(db.Integer)
    approval_status = db.Column(db.String(10), default="Pending")
    status = db.Column(db.String(20), default="Not Blacklisted")

    drives = db.relationship("Drive", backref="company")

class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"))
    job_title = db.Column(db.String(50))
    job_description = db.Column(db.String(1000))
    eligibility = db.Column(db.String(200))
    deadline = db.Column(db.String(10))
    status = db.Column(db.String(10), default="Pending")

    applications = db.relationship("Application", backref="drive")

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"))
    drive_id = db.Column(db.Integer, db.ForeignKey("drive.id"))
    status = db.Column(db.String(10), default="Applied")