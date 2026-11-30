from flask import request
from cache import invalidate_cache
from extension import db
from models import Trek, Staff
from . import slotupdate_bp
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from models.enums import Roles

@slotupdate_bp.patch("/staff/slots")
@role_required(Roles.STAFF.value)
def update_slots():
    data = request.get_json()
    if not data:
        return {"error": "Request body must contain JSON"}, 400
    trek_id = int(data.get("trek_id"))
    if not trek_id:
        return {"error": "Invalid trek_id value."}, 400
    user_id = int(get_jwt_identity())
    new_slots = data.get("available_slots")
    staff = Staff.query.filter_by(user_id=user_id).first()
    trek = db.session.get(Trek, trek_id)
    if not staff or not trek or trek.assigned_staff_id != staff.id:
        return {"error": "Unauthorized access or trek not found."}, 403
    try:
        available_slots = int(new_slots)
    except Exception:
        return {"error": "Invalid available_slots value."}, 400
    if available_slots < 0 or available_slots > trek.total_slots:
        return {"error": f"available_slots must be between 0 and {trek.total_slots}."}, 400
    trek.available_slots = available_slots
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek slots updated successfully."}, 200