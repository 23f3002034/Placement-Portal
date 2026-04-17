import os
from flask import Flask
from application.database import db
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__, instance_path='/tmp')

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'secret123')

    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:////tmp/placement.sqlite3')
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.debug = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')
    
    db.init_app(app)

    with app.app_context():
        from application import controllers 
        
        from application.models import Admin
        db.create_all()
        
        admin = Admin.query.filter_by(username='admin').first()
        if admin is None:
            admin = Admin(username='admin', password='admin123')
            db.session.add(admin)
            db.session.commit()
        
    return app

app = create_app()

if __name__ == '__main__':
    app.run()
