from flask import jsonify, request
from extension import db
from models import User, Staff
from . import staffmanagement_bp
from dict import staff_to_dict
from models.enums import Roles, Status
from auth import role_required
from schemas import StaffCreateSchema, StaffUpdateSchema, load_schema

@staffmanagement_bp.get("/admin/staff/list")
@role_required(Roles.ADMIN.value)
def list_staff():
    staff_members = (
        Staff.query.join(User, Staff.user_id == User.id)
        .filter(User.role == Roles.STAFF)
        .order_by(User.name)
        .all()
    )
    return {
        "list": [
            {
                **staff_to_dict(member),
                "name": member.user.name,
                "email": member.user.email,
                "phone": member.user.phone,
                "status": member.user.status.value,
            }
            for member in staff_members
        ]
    }, 200

@staffmanagement_bp.get("/admin/staff/options")
@role_required(Roles.ADMIN.value)
def staff_options():
    rows = (
        Staff.query.join(User, Staff.user_id == User.id)
        .filter(User.status == Status.ACTIVE)
        .order_by(User.name)
        .all()
    )
    return {"message" : [{"staff_id": s.id, "name": s.user.name} for s in rows]}, 200

@staffmanagement_bp.post("/admin/staff/create")
@role_required(Roles.ADMIN.value)
def create_staff():
    data, errors = load_schema(StaffCreateSchema(), request.get_json(silent=True) or {})
    if errors:
        return {"errors": errors}, 400
    if User.query.filter(
        (User.username == data["username"]) | (User.email == data["email"])
    ).first():
        return {"error": "Username or email already exists."}, 409
    user = User(
        username=data["username"],
        email=data["email"],
        name=data["name"],
        phone=data["phone"],
        role=Roles.STAFF,
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()
    staff = Staff(user_id=user.id, experience_years=data["experience_years"])
    db.session.add(staff)
    db.session.commit()
    return {"message" : "Staff created."}, 201

@staffmanagement_bp.put("/admin/staff/update")
@role_required(Roles.ADMIN.value)
def update_staff():
    data, errors = load_schema(StaffUpdateSchema(), request.get_json(silent=True) or {})
    if errors:
        return {"errors": errors}, 400
    staff = db.session.get(Staff, data["staff_id"])
    if staff is None:
        return jsonify(error="Staff member not found."), 404
    user = staff.user
    duplicate_email = User.query.filter(
        User.email == data["email"], User.id != user.id
    ).first()
    if duplicate_email:
        return {"error": "Email already registered."}, 409
    user.name = data["name"]
    user.email = data["email"]
    user.phone = data["phone"]
    if data["password"]:
        user.set_password(data["password"])
    staff.experience_years = data["experience_years"]
    db.session.commit()
    return {"message" : "Staff updated."}, 200
