from bson import ObjectId
from flask import Blueprint, jsonify, request
from db import db
from auth import permission_required
from datetime import datetime

bp_users = Blueprint('bp_users', __name__)

# --- RUTA PARA CREAR USUARIO ---
@bp_users.route('/', methods=['POST'])
def crear_usuario():
    try:
        data = request.get_json()
        
        # Leemos el JSON (aceptamos que el usuario mande 'Username' o 'username')
        username = data.get("username") or data.get("Username")
        password = data.get("password") or data.get("Password")
        email = data.get("email") or data.get("Email")
        role = data.get("role") or data.get("Role") or "user"

        if not username or not password:
            return jsonify({"error": "Username y Password son obligatorios"}), 400

        # GUARDAMOS SOLO EN MINÚSCULAS (Estructura limpia)
        nuevo_usuario = {
            "username": username,
            "password": password,
            "email": email,
            "role": role.lower(), # Guardamos el rol en minúsculas para consistencia
            "active": True,
            "created_at": datetime.now() 
        }
        
        result = db.users.insert_one(nuevo_usuario)
        return jsonify({
            "result": "Usuario creado con éxito",
            "id": str(result.inserted_id)
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# --- RUTA PARA VER MI PERFIL ---
@bp_users.route('/me', methods=['GET'])
@permission_required('admin') # El decorador ahora buscará 'admin' en minúsculas
def get_me_info(user_id: ObjectId):
    user = db.users.find_one({'_id': user_id})
    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404
    
    response = {
        "id": str(user['_id']),
        "username": user.get("username"),
        "email": user.get("email"),
        "role": user.get("role")
    }
    return jsonify(response), 200


# --- RUTA PARA LISTAR TODOS ---
@bp_users.route('/', methods=['GET'])
def get_usuarios():
    try:
        # Buscamos y convertimos a lista
        users_list = list(db.users.find({}, {'password': 0}))
        
        for u in users_list:
            u['id'] = str(u.pop('_id'))
            
        return jsonify(users_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500