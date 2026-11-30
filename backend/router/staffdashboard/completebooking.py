from flask import request
from extension import db
from models import Booking, Staff
from models.enums import Booking_Status, Roles
from flask_jwt_extended import get_jwt_identity
from datetime import datetime
from . import completebooking_bp
from auth import role_required

@completebooking_bp.patch("/staff/bookings/complete")
@role_required(Roles.STAFF.value)
def complete_booking():
    data = request.get_json()
    user_id = int(get_jwt_identity())
    booking_id = data.get("booking_id")
    staff = Staff.query.filter_by(user_id=user_id).first()
    booking = db.session.get(Booking, booking_id)
    if not staff or not booking or booking.trek.assigned_staff_id != staff.id:
        return {"error": "Unauthorized access. You do not manage this trek."}, 403
    if booking.status != Booking_Status.BOOKED:
        return {"error": f"Cannot mark as completed. Booking is currently {booking.status.value}."}, 400
    booking.status = Booking_Status.COMPLETED
    booking.completed_at = datetime.utcnow()
    db.session.commit()
    return {"message": "Trekker successfully marked as completed."}, 200