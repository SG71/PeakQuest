from flask import request
from . import admindlogin_bp
from models import User
from models.enums import Roles, Status
from router.token.token_management import issue
from schemas import CredentialsSchema, load_schema

@admindlogin_bp.post("/admin/login")
def login():
    data, errors = load_schema(CredentialsSchema(), request.get_json(silent=True) or {})
    if errors:
        return {"errors": errors}, 400
    user = User.query.filter(User.email == data["email"]).first()
    if user is None or not user.check_password(data["password"]):
        return {"error" : "Invalid credentials."}, 401
    if user.status != Status.ACTIVE:
        return {"error": "Your account is not active."}, 403
    if user.role != Roles.ADMIN:
        return {"error": "Admin access required."}, 403
    access, refresh = issue(user)
    return {"access_token": access, "refresh_token": refresh, "role": user.role.value}, 200