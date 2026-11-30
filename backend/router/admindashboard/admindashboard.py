from auth import role_required
from . import admindashboard_bp
from models.enums import Roles
from models import Trek, User, Staff, Booking
from models.enums import Roles, Booking_Status, Status

@admindashboard_bp.get("/admin/dashboard")
@role_required(Roles.ADMIN.value)
def admin_dashboard():
    return {
        "total_treks" : Trek.query.count(),
        "total_users" : User.query.filter(User.role == Roles.TREKKER).count(),
        "total_staff" : Staff.query.count(),
        "total_bookings" : Booking.query.count(),
        "active_bookings" : Booking.query.filter(Booking.status == Booking_Status.BOOKED).count(),
        "blocked_accounts" : User.query.filter(User.status == Status.BLACKLIST).count(),
    }, 200





