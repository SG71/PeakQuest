import time
from redis.exceptions import RedisError
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    get_jwt, get_jwt_identity, jwt_required,
)
from extension import redis_client
from extension import db
from models import User
from flask import Blueprint
from models.enums import Status

refresh_bp = Blueprint("refresh", __name__, url_prefix="/api")

PREFIX = "jwt:blocklist:"

def revoke(jti, exp):
    ttl = int(exp - time.time())
    if ttl > 0: 
        redis_client.setex(PREFIX + jti, ttl, "revoked")

def is_revoked(jti):
    try:
        return redis_client.exists(PREFIX + jti) == 1
    except RedisError:
        return True

def issue(user):
    access = create_access_token(identity=str(user.id), additional_claims={"role": user.role.value})
    refresh = create_refresh_token(identity=str(user.id))
    return access, refresh

@refresh_bp.post("/refresh")
@jwt_required(refresh=True) 
def refresh():
    claims = get_jwt()
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None:
        return {"error" : "User no longer exists."}, 401
    if user.status != Status.ACTIVE:
        return {"error": "Your account is not active."}, 403
    revoke(claims["jti"], claims["exp"])
    access, new_refresh = issue(user)  
    return {"access_token" : access, "refresh_token" : new_refresh, "role" : user.role}, 200