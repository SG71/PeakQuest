from functools import wraps
from flask_jwt_extended import get_jwt, verify_jwt_in_request

def role_required(*allowed_roles):
    if not allowed_roles:
        raise ValueError("At least one role must be specified.")
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            verify_jwt_in_request()
            if get_jwt().get("role") not in allowed_roles:
                return {
                    "error": "You do not have permission to access this resource."
                }, 403
            return view(*args, **kwargs)
        return wrapped_view
    return decorator
