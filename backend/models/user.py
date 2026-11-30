from sqlalchemy import Enum as SQLEnum
from werkzeug.security import generate_password_hash, check_password_hash
from extension import db
from models.enums import Roles, Status

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(10))
    role = db.Column(SQLEnum(Roles, values_callable=lambda enum_cls: [item.value for item in enum_cls], name="user_role",), nullable=False, default=Roles.TREKKER,)
    status = db.Column(SQLEnum(Status, values_callable=lambda enum_cls: [item.value for item in enum_cls], name="user_status",), nullable=False, default=Status.ACTIVE,)
    staff_profile = db.relationship("Staff", back_populates="user", uselist=False, cascade="all, delete-orphan",)
    bookings = db.relationship("Booking", back_populates="user", cascade="all, delete-orphan",)
    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)
    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)
