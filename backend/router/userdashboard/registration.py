from flask import request
from sqlalchemy.exc import IntegrityError
from extension import db
from models import User
from models.enums import Roles
from schemas import UserRegistrationSchema, load_schema
from . import userregistration_bp

@userregistration_bp.post("/user/register")
def register():
    data, errors = load_schema(UserRegistrationSchema(), request.get_json(silent=True) or {})
    if errors:
        return {"errors": errors}, 400

    if User.query.filter(User.username == data["username"]).first():
        return {"error" : "Username already taken."}, 409
    if User.query.filter(User.email == data["email"]).first():
        return {"error" : "Email already registered."}, 409

    user = User(
        username=data["username"],
        email=data["email"],
        name=data["name"],
        phone=data["phone"],
        role=Roles.TREKKER,
    )
    user.set_password(data["password"])
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error" : "Username or email already exists."}, 409
    except Exception:
        db.session.rollback()
        return {"error": "Internal server error."}, 500
    return {"message" : "Registration successful. Please log in."}, 201
