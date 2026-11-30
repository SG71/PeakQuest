from sqlalchemy import Enum as SQLEnum
from extension import db
from models.enums import Difficulties, Trek_Status

class Trek(db.Model):
    __tablename__ = "treks"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    difficulty = db.Column(SQLEnum(Difficulties, values_callable=lambda enum_cls: [item.value for item in enum_cls], name="trek_difficulty",), nullable=False, default=Difficulties.EASY)
    duration_days = db.Column(db.Integer, nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(SQLEnum(Trek_Status, values_callable=lambda enum_cls: [item.value for item in enum_cls], name="trek_status",), nullable=False, default=Trek_Status.PENDING,)
    price = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey("staff.id", ondelete="SET NULL"), nullable=True,)
    staff = db.relationship("Staff", back_populates="treks")
    bookings = db.relationship("Booking", back_populates="trek", cascade="all, delete-orphan",)
