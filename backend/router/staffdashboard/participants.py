from flask import request
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from . import participants_bp
from models.enums import Roles
from extension import db
from models import Trek, Booking, Staff
from dict import user_to_dict

@participants_bp.post("/staff/participants")
@role_required(Roles.STAFF.value)
def trek_participants():
    data = request.get_json()
    trek_id = int(data.get("trek_id"))
    if not trek_id:
        return {"error": "Invalid trek_id value."}, 400
    user_id = int(get_jwt_identity())
    staff = Staff.query.filter_by(user_id=user_id).first()
    if not staff:
        return {"error": "Staff profile not found."}, 404
    trek = db.session.get(Trek, trek_id)
    if not trek or trek.assigned_staff_id != staff.id:
        return {"error": "Unauthorized access or trek not found."}, 403
    bookings = Booking.query.filter_by(trek_id=trek.id).all()
    participants = []
    for booking in bookings:
        user_data = user_to_dict(booking.user)
        user_data["booking_id"] = booking.id
        user_data["booking_status"] = booking.status.value
        user_data["booking_date"] = booking.booking_date.isoformat()
        participants.append(user_data)   
    return {"participants": participants}, 200