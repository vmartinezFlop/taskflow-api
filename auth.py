from functools import wraps
from bson import ObjectId
from flask import jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

def permission_required(required_role):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            
            # Comparamos ambos en mayúsculas para evitar errores
            user_role = str(claims.get("role", "")).upper()
            if user_role != required_role.upper():
                return jsonify(msg=f"Requiere rol {required_role}"), 403
            
            current_user = ObjectId(get_jwt_identity())
            return fn(current_user, *args, **kwargs)
        return decorator
    return wrapper