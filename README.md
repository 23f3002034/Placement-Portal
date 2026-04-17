# Placement Portal App
# Built by - Suhani Maheshwari

This is a placement portal web application project. It has been built as an effort to help institutes manage student applications, companies and placement drives efficiently. Visit https://placement-portal-suhani-maheshwari.vercel.app to see this web app running.

The application code is divided into four main sections:
1. app.py - this is the main code which runs the app.
2. templates - containing all the HTML templates.
3. static - containing the CSS file used for styling the app.
4. application - containing controllers.py (for defining API routes), database.py (for initializing database), models.py (for defining database entities like student, company, admin, etc.)

## Technologies & Frameworks Used

| Technology / Library | Purpose |
| :--- | :--- |
| **Flask** | Core backend web framework |
| **SQLAlchemy** | Object Relational Mapper (ORM) for database interactions |
| **Jinja2** | Template engine for rendering dynamic HTML pages |
| **Flask-Login** | User authentication and secure session management |
| **SQLite** | Lightweight local database for storing user data |
| **HTML5 / CSS3** | Frontend structure and responsive styling |
| **YAML** | Documentation of created API endpoints |

To run the application on your local machine, clone this repository and run the 'app.py' file.
You can also type 'python app.py' in the command line and press 'Enter' on the keyboard.

## How to test the app?
Register using some fictitious student and company names. Now, login as the admin using the username, 'admin' and password, 'admin123'. After logging in as admin, you will be able to see the admin dashboard, wherein you must approve the companies which you just registered for them to be able to login. Now, go back to the login page. You should be now able to login using the company names and passwords which you just created and also login as students. Now, you can create placemnt drives as company and apply to those drives (after admin approval) as student. To check all the app functionalities, try to deliberately enter incorrect login credentials, blacklist from admin dashboard, use the search and update profile buttons. There is a lot to explore. Just remember, the fictitious data you enter will vanish after every session restore. Only the admin username and password remains permanent.
