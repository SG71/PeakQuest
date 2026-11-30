from flask_jwt_extended import (
    decode_token, get_jwt, get_jwt_identity, jwt_required,
)
from router.token.token_management import revoke
from flask import request
from . import adminlogout_bp

@adminlogout_bp.post("/admin/logout")
@jwt_required(refresh=True)
def logout():
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    revoke(claims["jti"], claims["exp"])
    access_token = (request.get_json()).get("access_token")
    if access_token:
        try:
            decoded = decode_token(access_token)
            if decoded.get("type") == "access" and decoded.get("sub") == str(user_id):
                revoke(decoded["jti"], decoded["exp"])
        except Exception:
            pass  
    return {"message" : "Logged out."}, 200


