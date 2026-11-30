from flask import request
from cache import invalidate_cache
from extension import db
from models import Trek, Staff
from models.enums import Trek_Status
from . import statusupdate_bp
from flask_jwt_extended import get_jwt_identity
from models.enums import Roles
from auth import role_required

@statusupdate_bp.patch("/staff/status")
@role_required(Roles.STAFF.value)
def update_trek_status():
    data = request.get_json()
    trek_id = int(data.get("trek_id"))
    if not trek_id:
        return {"error": "Invalid trek_id value."}, 400
    user_id = int(get_jwt_identity())
    target_status = data.get("status")
    staff = Staff.query.filter_by(user_id=user_id).first()
    trek = db.session.get(Trek, trek_id)
    if not staff or not trek or trek.assigned_staff_id != staff.id:
        return {"error": "Unauthorized access or trek not found."}, 403
    STATUS_MAP = {enum.value: enum for enum in Trek_Status}
    if target_status not in STATUS_MAP:
        return {"error": f"Invalid status. Allowed values: {list(STATUS_MAP.keys())}"}, 400
    trek.status = STATUS_MAP[target_status]
    db.session.commit()
    invalidate_cache()
    return {"message": f"Trek status updated to {target_status}."}, 200