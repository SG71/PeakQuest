from flask import request
from cache import invalidate_cache
from extension import db
from models import Trek
from models.enums import Trek_Status, Roles
from . import approvetrek_bp
from auth import role_required

@approvetrek_bp.patch("/admin/treks/approve")
@role_required(Roles.ADMIN.value)
def approve_trek():
    data = request.get_json()
    trek_id = data.get("trek_id")
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return {"error": "Trek not found."}, 404
    if trek.status != Trek_Status.PENDING:
        return {"error": f"Cannot approve trek. Current status is {trek.status.value}."}, 400
    trek.status = Trek_Status.APPROVED
    db.session.commit()
    invalidate_cache()
    return {"message": "Trek approved successfully."}, 200