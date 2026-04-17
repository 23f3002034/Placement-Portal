from flask import Flask, render_template, request, redirect, session, current_app as app
from flask import current_app as app
from .models import Admin, Student, Company, Drive, Application
from .database import db
from datetime import datetime

def auto_close_expired_drives():
    # Fetch today's date
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Logic: If drive is Approved but the deadline date is less than today, close it.
    expired_drives = Drive.query.filter(Drive.status == "Approved", Drive.deadline < today).all()
    
    for drive in expired_drives:
        drive.status = "Closed"
    
    if expired_drives:
        db.session.commit()

@app.route("/")
def home():
    return render_template("home.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.password == password:
            session['role'] = 'admin'
            return redirect('/admin')

        student = Student.query.filter_by(name=username).first()
        if student and student.password == password and student.status == "Not Blacklisted":
            session['role'] = 'student'
            session['user_id'] = student.id
            return redirect('/student')
        if student and student.password == password  and student.status == "Blacklisted":
            return render_template('blacklisted.html')

        company = Company.query.filter_by(name=username).first()
        if (company and company.approval_status == 'Pending'):
            return render_template('approval_pending.html')
        if (company and company.password == password and company.approval_status == 'Approved' and company.status == "Not Blacklisted"):
            session['role'] = 'company'
            session['user_id'] = company.id
            return redirect('/company')
        if (company and company.status == "Blacklisted"):
            return render_template('blacklisted.html')
        if (company and company.approval_status == 'Rejected'):
            return render_template('rejection.html')
        return render_template('invalid_credentials.html')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form['role']
        email = request.form['email']
        password = request.form['password']
        username = request.form['username']

        if role == "student":
            existing = Student.query.filter_by(email=email).first()
            if existing:
                return render_template('existing_email.html')
            new_student = Student(name=username, email=email, password=password)
            db.session.add(new_student)
            db.session.commit()

        if role == "company":
            existing = Company.query.filter_by(email=email).first()
            if existing:
                return render_template('existing_email.html')
            new_company = Company(name=username, email=email, password=password)
            db.session.add(new_company)
            db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/admin')
def admin_dashboard():
    auto_close_expired_drives()
    students = Student.query.all()
    companies = Company.query.all()
    drives = Drive.query.all()
    applications = Application.query.all()

    return render_template('admin_dashboard.html',
        total_students=len(students),
        total_companies=len(companies),
        total_drives=len(drives),
        total_applications=len(applications),
        students=students,
        companies=companies,
        drives=drives,
        applications=applications)


@app.route('/admin/company/approve/<int:company_id>')
def approve_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.approval_status = "Approved"
        db.session.commit()
    return redirect('/admin')


@app.route('/admin/drive/approve/<int:drive_id>')
def approve_drive(drive_id):
    drive = Drive.query.get(drive_id)
    if drive:
        drive.status = "Approved"
        db.session.commit()
    return redirect('/admin')

@app.route('/company')
def company_dashboard():
    auto_close_expired_drives()
    company_id = session.get('user_id')
    company = Company.query.get(company_id)
    drives = Drive.query.filter_by(company_id=company_id).all()
    return render_template('company_dashboard.html', company=company, drives=drives)


@app.route('/company/create_drive', methods=['GET', 'POST'])
def create_drive():
    if request.method == 'POST':
        company_id = session.get('user_id')
        new_drive = Drive(
            company_id=company_id,
            job_title=request.form['job_title'],
            job_description=request.form['job_description'],
            eligibility=request.form['eligibility'],
            deadline=request.form['deadline'])
        db.session.add(new_drive)
        db.session.commit()
        return redirect('/company')
    return render_template('create_drive.html')

@app.route('/student')
def student_dashboard():
    auto_close_expired_drives()
    student_id = session.get('user_id')
    student = Student.query.get(student_id)
    approved_drives = Drive.query.filter_by(status="Approved").all()
    applications = Application.query.filter_by(student_id=student_id).all()

    return render_template('student_dashboard.html', student=student, drives=approved_drives, applications=applications)


@app.route('/apply/<int:drive_id>')
def apply(drive_id):
    student_id = session.get('user_id')
    existing = Application.query.filter_by(student_id=student_id, drive_id=drive_id).first()
    if existing:
        return render_template('already_applied.html')

    new_application = Application(student_id=student_id, drive_id=drive_id)
    db.session.add(new_application)
    db.session.commit()
    return redirect('/student')

@app.route('/company/applications/<int:drive_id>')
def view_applications(drive_id):
    drive = Drive.query.get(drive_id)
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template('view_applications.html', drive=drive, applications=applications)


@app.route('/company/update_status/<int:app_id>/<status>')
def update_status(app_id, status):
    application = Application.query.get(app_id)
    if application:
        application.status = status
        db.session.commit()
    return redirect(f'/company/applications/{application.drive_id}')

@app.route('/logout')
def logout():
    session.clear()
    return render_template('login.html')

@app.route('/admin/company/reject/<int:company_id>')
def reject_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.approval_status = "Rejected"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/company/blacklist/<int:company_id>')
def blacklist_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.status = "Blacklisted"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/student/view/<int:student_id>')
def view_student(student_id):
    student = Student.query.get(student_id)
    return render_template("view_student.html", student=student)

@app.route('/admin/student/blacklist/<int:student_id>')
def blacklist_student(student_id):
    student = Student.query.get(student_id)
    if student:
        student.status = "Blacklisted"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/drive/reject/<int:drive_id>')
def reject_drive(drive_id):
    drive = Drive.query.get(drive_id)
    if drive:
        drive.status = "Rejected"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/drive/view/<int:drive_id>')
def view_drive(drive_id):
    drive = Drive.query.get(drive_id)
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template("view_drive.html", drive=drive, applications=applications)

@app.route('/admin/drive/close/<int:drive_id>')
def close_drive(drive_id):
    drive = Drive.query.get(drive_id)
    if drive:
        drive.status = "Closed"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/search')
def admin_search():
    query = request.args.get('query')
    if not query:
        return redirect('/admin')
    students = Student.query.filter(
        Student.name.ilike(f"%{query}%")).all()

    companies = Company.query.filter(
        Company.name.ilike(f"%{query}%")).all()

    drives = Drive.query.filter(
        Drive.job_title.ilike(f"%{query}%")).all()
    return render_template("search_results.html", query=query, students=students, companies=companies, drives=drives)

@app.route('/update_student_profile', methods=['GET', 'POST'])
def update_student_profile():
    student_id = session.get('user_id')
    student = Student.query.get(student_id)

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        resume = request.form.get('resume')
        department = request.form.get('department')
        about = request.form.get('about')

        if name:
            student.name = name
        if email:
            student.email = email
        if password:
            student.password = password
        if resume:
            student.resume = resume
        if department:
            student.department = department
        if about:
            student.about = about
        db.session.commit()
    return render_template('update_student_profile.html', student=student)

@app.route('/update_company_profile', methods=['GET', 'POST'])
def update_company_profile():
    company_id = session.get('user_id')
    company = Company.query.get(company_id)

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        website = request.form.get('website')
        hr_contact = request.form.get('hr_contact')

        if name:
            company.name = name
        if email:
            company.email = email
        if password:
            company.password = password
        if website:
            company.website = website
        if hr_contact:
            company.hr_contact = hr_contact
        db.session.commit()
    return render_template('update_company_profile.html', company=company)

@app.route('/admin/company/view/<int:company_id>')
def view_company(company_id):
    company = Company.query.get(company_id)
    return render_template("view_company.html", company=company)

@app.route('/admin/student/unblacklist/<int:student_id>')
def unblacklist_student(student_id):
    student = Student.query.get(student_id)
    if student:
        student.status = "Not Blacklisted"
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/company/unblacklist/<int:company_id>')
def unblacklist_company(company_id):
    company = Company.query.get(company_id)
    if company:
        company.status = "Not Blacklisted"
        db.session.commit()
    return redirect('/admin')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')