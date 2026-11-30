from flask import request
from extension import db
from models import Booking, User
from models.enums import Roles
from dict import booking_to_dict
from auth import role_required
from . import userhistory_bp

@userhistory_bp.get("/admin/users/history")
@role_required(Roles.ADMIN.value)
def user_history():
    user_id = request.args.get("user_id")
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found."}, 404
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.booking_date.desc()).all()
    return {
        "history": [booking_to_dict(b) for b in bookings]
    }, 200