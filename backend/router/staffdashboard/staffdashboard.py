from flask_jwt_extended import get_jwt_identity
from . import staffdashboard_bp
from models.enums import Roles
from models import Trek, Booking, Staff
from models.enums import Booking_Status
from dict import trek_to_dict
from auth import role_required

@staffdashboard_bp.get("/staff/dashboard")
@role_required(Roles.STAFF.value)
def staff_dashboard():
    user_id = int(get_jwt_identity())
    staff = Staff.query.filter_by(user_id=user_id).first()    
    if not staff:
        return {"error": "Staff profile not found."}, 404
    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff.id).all()
    dashboard_data = []
    for trek in assigned_treks:
        trek_data = trek_to_dict(trek)
        trekker_count = Booking.query.filter_by(trek_id=trek.id, status=Booking_Status.BOOKED).count()
        trek_data["registered_trekkers_count"] = trekker_count
        dashboard_data.append(trek_data)    
    return {"assigned_treks": dashboard_data}, 200