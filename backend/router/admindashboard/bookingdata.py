from models import Booking
from dict import booking_to_dict
from . import bookingdata_bp
from models.enums import Roles
from auth import role_required

@bookingdata_bp.get("/admin/bookings/list")
@role_required(Roles.ADMIN.value)
def list_all_bookings():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return {"list": [booking_to_dict(b) for b in bookings]}, 200
