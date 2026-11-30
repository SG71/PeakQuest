from datetime import datetime, timezone
from flask import request
from cache import get_set_cache, cache_key
from models import Trek
from models.enums import Trek_Status, Difficulties, Roles
from dict import trek_to_dict
from . import availabletrek_bp
from auth import role_required

@availabletrek_bp.get("/user/treks")
@role_required(Roles.TREKKER.value)
def view_available_treks():
    def load_treks():
        today = datetime.now(timezone.utc).date()
        query = Trek.query.filter(
            Trek.status == Trek_Status.OPEN,
            Trek.end_date >= today,
        )
        difficulty = request.args.get("difficulty")
        location = request.args.get("location")
        duration = request.args.get("duration")
        if difficulty:
            query = query.filter(Trek.difficulty == Difficulties(difficulty))
        if location:
            query = query.filter(Trek.location.ilike(f"%{location}%"))
        if duration and duration.isdigit():
            query = query.filter(Trek.duration_days == int(duration))
        return [trek_to_dict(trek) for trek in query.all()]
    treks = get_set_cache(
        cache_key("available"),
        load_treks,
    )
    return {"treks": treks}, 200