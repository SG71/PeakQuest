from datetime import datetime, timezone
from flask import request
from cache import invalidate_cache
from extension import db
from models import User, Trek, Booking
from models.enums import Trek_Status, Booking_Status, Roles
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from . import booktrek_bp

@booktrek_bp.post("/user/bookings/create")
@role_required(Roles.TREKKER.value)
def book_trek():
    data = request.get_json()
    user_id = int(get_jwt_identity())
    trek_id = data.get("trek_id")
    user = db.session.get(User, user_id)
    trek = db.session.get(Trek, trek_id)
    if not user or not trek:
        return {"error": "User or Trek not found."}, 404
    if trek.end_date < datetime.now(timezone.utc).date():
        return {"error": "This trek has ended and is no longer available for booking."}, 400
    if trek.status != Trek_Status.OPEN:
        return {"error": "This trek is currently not open for booking."}, 400
    if trek.available_slots <= 0:
        return {"error": "Trek is fully booked."}, 400
    existing_booking = Booking.query.filter_by(
        user_id=user.id, 
        trek_id=trek.id, 
        status=Booking_Status.BOOKED
    ).first()
    if existing_booking:
        return {"error": "You have already booked this trek."}, 409
    booking = Booking(user_id=user.id, trek_id=trek.id, status=Booking_Status.BOOKED)
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek booked successfully."}, 201