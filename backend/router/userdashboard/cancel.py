from flask import request
from cache import invalidate_cache
from extension import db
from models import Booking
from models.enums import Booking_Status, Roles
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from datetime import datetime
from . import cancel_bp

@cancel_bp.patch("/user/bookings/cancel")
@role_required(Roles.TREKKER.value)
def cancel_booking():
    data = request.get_json()
    user_id = int(get_jwt_identity())
    booking_id = data.get("booking_id")
    booking = db.session.get(Booking, booking_id)
    if not booking or booking.user_id != user_id:
        return {"error": "Booking not found or unauthorized."}, 404
    if booking.status != Booking_Status.BOOKED:
        return {"error": f"Cannot cancel a booking that is currently {booking.status.value}."}, 400
    booking.status = Booking_Status.CANCELLED
    booking.cancelled_at = datetime.utcnow()
    booking.trek.available_slots += 1
    db.session.commit()
    invalidate_cache()
    return {"message": "Booking cancelled successfully."}, 200
