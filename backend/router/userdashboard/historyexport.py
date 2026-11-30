import os
from celery.result import AsyncResult
from flask import request, send_file
from flask_jwt_extended import get_jwt_identity
from config import Config
from extension import redis_client
from models.enums import Roles
from auth import role_required
from . import historyexport_bp
from celery_app import celery
from jobs import export_trekking_history

EXPORT_TTL = 7 * 24 * 60 * 60

@historyexport_bp.post("/user/history/export")
@role_required(Roles.TREKKER.value)
def request_history_export():
    user_id = get_jwt_identity()
    task = export_trekking_history.delay(int(user_id))
    redis_client.setex(
        f"export:{task.id}",
        EXPORT_TTL,
        str(user_id)
    )
    return {
        "export_id": task.id,
        "status": "queued"
    }, 202

@historyexport_bp.post("/user/history/export/status")
@role_required(Roles.TREKKER.value)
def history_export_status():
    data = request.get_json()
    export_id = data.get("export_id")
    if not export_id:
        return {"error": "Invalid export_id value."}, 400
    user_id = str(get_jwt_identity())
    owner = redis_client.get(f"export:{export_id}")
    if owner is None or owner != user_id:
        return {"error": "Export not found"}, 404
    task = AsyncResult(export_id, app=celery)
    if task.failed():
        return {"status": "failed"}, 500
    if not task.successful():
        return {"status": task.state.lower()}, 200
    return {
        "status": "completed",
        "download_url": "/api/user/history/export/download"
    }, 200

@historyexport_bp.post("/user/history/export/download")
@role_required(Roles.TREKKER.value)
def download_history_export():
    data = request.get_json()
    export_id = data.get("export_id")
    if not export_id:
        return {"error": "Invalid export_id value."}, 400
    user_id = str(get_jwt_identity())
    owner = redis_client.get(f"export:{export_id}")
    if owner is None or owner != user_id:
        return {"error": "Export not found"}, 404
    task = AsyncResult(export_id, app=celery)
    if not task.successful():
        return {"error": "Export is not ready"}, 409
    export_path = os.path.join(Config.EXPORT_DIR, f"{export_id}.csv")
    if not os.path.exists(export_path):
        return {"error": "Export file not found"}, 404
    return send_file(
        export_path,
        mimetype="text/csv",
        as_attachment=True,
        download_name="trekking_history.csv"
    )