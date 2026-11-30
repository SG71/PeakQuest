from flask import request
from datetime import date
from cache import get_set_cache, invalidate_cache
from extension import db
from models import Trek, Staff
from . import trekmanagement_bp
from models.enums import Difficulties, Trek_Status, Status, Roles
from dict import trek_to_dict
from auth import role_required

DIFFICULTIES = {enum.value: enum for enum in Difficulties}
TREK_STATUSES = {enum.value: enum for enum in Trek_Status}

@trekmanagement_bp.get("/admin/treks/list")
@role_required(Roles.ADMIN.value)
def list_treks():
    trek_data = get_set_cache(
        "admin-list",
        lambda: [trek_to_dict(trek) for trek in Trek.query.all()],
    )
    return {"list": trek_data}, 200

@trekmanagement_bp.post("/admin/treks/create")
@role_required(Roles.ADMIN.value)
def create_trek():
    data = request.get_json()
    if not data:
        return {"error": "Request body must contain JSON"}, 400
    data["start_date"] = date.fromisoformat(data["start_date"])
    data["end_date"] = date.fromisoformat(data["end_date"])
    data["difficulty"] = DIFFICULTIES[data["difficulty"]]
    data["status"] = TREK_STATUSES[data["status"]]
    trek = Trek(**data)
    db.session.add(trek)
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek successfully created"}, 201

@trekmanagement_bp.put("/admin/treks/update")
@role_required(Roles.ADMIN.value)
def update_trek():
    data = request.get_json()
    if not data:
        return {"error": "Request body must contain JSON"}, 400
    trek_id = data.get("trek_id")
    if trek_id is None:
        return {"error": "trek_id is required"}, 400
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return {"error": "Trek not found"}, 404
    if trek.status == Trek_Status.COMPLETED:
        return {"error": "Completed treks are read-only"}, 409
    trek.name = data.get("name", trek.name)
    trek.location = data.get("location", trek.location)
    trek.description = data.get("description", trek.description)
    trek.duration_days = data.get("duration_days", trek.duration_days)
    trek.total_slots = data.get("total_slots", trek.total_slots)
    trek.available_slots = data.get("available_slots", trek.available_slots)
    trek.price = data.get("price", trek.price)
    if "start_date" in data:
        trek.start_date = date.fromisoformat(data["start_date"])
    if "end_date" in data:
        trek.end_date = date.fromisoformat(data["end_date"])
    if "difficulty" in data:
        trek.difficulty = DIFFICULTIES[data["difficulty"]]
    if "status" in data:
        trek.status = TREK_STATUSES[data["status"]]
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek updated successfully"}, 200

@trekmanagement_bp.delete("/admin/treks/delete")
@role_required(Roles.ADMIN.value)
def delete_trek():
    data = request.get_json()
    trek_id = data.get("trek_id")
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return {"error" : "Trek not found."}, 404
    db.session.delete(trek)
    db.session.commit()
    invalidate_cache()
    return {"message" : "Trek deleted."}, 200

@trekmanagement_bp.put("/admin/treks/assign")
@role_required(Roles.ADMIN.value)
def assign_staff():
    data = request.get_json()
    trek_id = data.get("trek_id")
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return {"error" : "Trek not found."}, 404
    if trek.status == Trek_Status.COMPLETED:
        return {"error" : "Completed treks cannot be reassigned."}, 409
    staff_id = data.get("staff_id")
    if staff_id is None:
        trek.assigned_staff_id = None
    else:
        staff = db.session.get(Staff, (int)(staff_id))
        if staff is None:
            return {"error" : "Staff member not found."}, 404
        if staff.user.status in (Status.BLACKLIST, Status.DEACTIVATE):
            return {"error" : "Cannot assign an inactive or blacklisted staff member."}, 409
        trek.assigned_staff_id = staff.id
    db.session.commit()
    invalidate_cache()
    return {"message" : "Assignment updated."}, 200