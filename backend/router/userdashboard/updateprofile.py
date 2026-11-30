from flask import request
from extension import db
from models import User
from flask_jwt_extended import get_jwt_identity
from auth import role_required
from models.enums import Roles
from schemas import UserProfileUpdateSchema, load_schema
from . import updateprofile_bp

@updateprofile_bp.get("/user/profile")
@role_required(Roles.TREKKER.value)
def get_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found."}, 404
    return {
        "profile": {
            "name": user.name,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
        }
    }, 200


@updateprofile_bp.put("/user/profile")
@role_required(Roles.TREKKER.value)
def update_profile():
    data, errors = load_schema(
        UserProfileUpdateSchema(), request.get_json(silent=True) or {}
    )
    if errors:
        return {"errors": errors}, 400
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found."}, 404
    user.name = data.get("name", user.name)
    user.phone = data.get("phone", user.phone)
    if data.get("password"):
        user.set_password(data["password"])
    db.session.commit()
    return {"message": "Profile updated."}, 200