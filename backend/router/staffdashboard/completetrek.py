from flask import request
from cache import invalidate_cache
from extension import db
from models import Trek, Staff
from models.enums import Trek_Status, Booking_Status, Roles
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from datetime import datetime
from . import completetrek_bp

@completetrek_bp.patch("/staff/treks/complete_trek")
@role_required(Roles.STAFF.value)
def complete_trek():
    data = request.get_json()
    user_id = int(get_jwt_identity())
    trek_id = data.get("trek_id")
    staff = Staff.query.filter_by(user_id=user_id).first()
    trek = db.session.get(Trek, trek_id)
    if not staff or not trek or trek.assigned_staff_id != staff.id:
        return {"error": "Unauthorized access or trek not found."}, 403
    if trek.status == Trek_Status.COMPLETED:
        return {"error": "Trek is already marked as completed."}, 400
    trek.status = Trek_Status.COMPLETED
    for booking in trek.bookings:
        if booking.status == Booking_Status.BOOKED:
            booking.status = Booking_Status.COMPLETED
            booking.completed_at = datetime.utcnow()
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek and all active participants marked as completed."}, 200
