from flask import request
from extension import db
from models import User
from . import usermanagement_bp
from models.enums import Status, Roles
from dict import user_to_dict, booking_to_dict
from auth import role_required

STATUS = {enum.value: enum for enum in Status}

@usermanagement_bp.get("/admin/users/list")
@role_required(Roles.ADMIN.value)
def list_users():
    users = User.query.filter(User.role == Roles.TREKKER)
    user_data = [user_to_dict(user) for user in users]
    return {"list" : user_data}, 200

@usermanagement_bp.get("/admin/users/detail")
@role_required(Roles.ADMIN.value)
def user_detail():
    data = request.get_json()
    user_id = data.get("user_id")
    user = db.session.get(User, user_id)
    if user is None or user.role != Roles.TREKKER:
        return {"error" : "User not found."}, 404
    history = sorted(user.bookings, key=lambda b: b.booking_date, reverse=True)
    user_data = user_to_dict(user)
    booking = [booking_to_dict(b) for b in history]
    return {"user" : user_data, "bookings" : booking}, 200

@usermanagement_bp.patch("/admin/accounts/moderate")
@role_required(Roles.ADMIN.value)
def moderate_account():
    data = request.get_json()
    user_id = data.get("user_id")
    target_status_str = data.get("status")
    if target_status_str not in STATUS:
        return {"error": "Invalid status provided. Must be active, blacklist, or deactivate."}, 400
    user = db.session.get(User, user_id)
    if user is None:
        return {"error": "User not found."}, 404
    if user.role == Roles.ADMIN:
        return {"error": "Admin accounts cannot be modified here."}, 403
    user.status = STATUS[target_status_str]
    db.session.commit()
    return {"message": f"Account {user.username} status updated to {target_status_str}."}, 200
