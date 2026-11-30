from flask import request
from sqlalchemy import or_
from models import Trek, User, Staff
from models.enums import Roles
from dict import trek_to_dict, user_to_dict, staff_to_dict
from . import search_bp
from auth import role_required

@search_bp.get("/admin/search")
@role_required(Roles.ADMIN.value)
def global_search():
    query = request.args.get()
    if not query:
        return {"error": "Search query not found."}, 400
    treks = Trek.query.filter(or_(Trek.id == (int(query) if query.isdigit() else -1), Trek.name.ilike(f"%{query}%"))).all()
    users = User.query.filter(User.role == Roles.TREKKER, or_(User.id == (int(query) if query.isdigit() else -1), User.name.ilike(f"%{query}%"))).all()
    staff = Staff.query.join(User).filter(or_(Staff.id == (int(query) if query.isdigit() else -1), User.name.ilike(f"%{query}%"))).all()
    return {
        "results": {
            "treks": [trek_to_dict(t) for t in treks],
            "users": [user_to_dict(u) for u in users],
            "staff": [staff_to_dict(s) for s in staff]
        }
    }, 200
