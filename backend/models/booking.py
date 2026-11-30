from datetime import datetime
from sqlalchemy import Enum as SQLEnum, Index
from extension import db
from models.enums import Booking_Status

class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False,)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id", ondelete="CASCADE"), nullable=False,)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False,)
    status = db.Column(SQLEnum(Booking_Status, values_callable=lambda enum_cls: [item.value for item in enum_cls], name="booking_status",), nullable=False, default=Booking_Status.BOOKED,)
    cancelled_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    user = db.relationship("User", back_populates="bookings")
    trek = db.relationship("Trek", back_populates="bookings")
    __table_args__ = (Index("active_booking", "user_id", "trek_id", unique=True, sqlite_where=db.text("status = 'Booked'"),),)
