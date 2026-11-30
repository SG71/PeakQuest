from app import app
from extension import db
from models import User
from models.enums import Roles

ADMIN_USERNAME = "admin"
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "Admin@123"

def create_database():
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(username = ADMIN_USERNAME).first()
        if admin is None:
            admin = User(
                username = ADMIN_USERNAME,
                email = ADMIN_EMAIL,
                name = "Admin",
                role = Roles.ADMIN,
            )
            admin.set_password(ADMIN_PASSWORD)
            db.session.add(admin)
            db.session.commit()
            print("Database created.")
            print("Admin created.")
        else:
            print("Database already exists.")
            print("Admin already exists.")

if __name__ == "__main__":
    create_database()
