from flask_jwt_extended import get_jwt_identity
from auth import role_required
from . import userdashboard_bp
from models.enums import Roles
from extension import db
from models import User, Booking
from dict import trek_to_dict, booking_to_dict
@userdashboard_bp.get("/user/dashboard")
@role_required(Roles.TREKKER.value)
def user_dashboard():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found."}, 404
    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.booking_date.desc()).all()    
    history = []
    for b in bookings:
        b_dict = booking_to_dict(b)
        b_dict["trek_details"] = trek_to_dict(b.trek)
        b_dict["trek_details"]["current_status"] = b.trek.status.value 
        history.append(b_dict)    
    return {"bookings": history}, 200
