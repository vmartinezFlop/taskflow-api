from bson import ObjectId
from flask import Blueprint, jsonify, request
from db import db
from auth import permission_required
from datetime import datetime

bp_tasks = Blueprint('bp_tasks', __name__)

# --- OBTENER TAREAS DEL USUARIO LOGUEADO ---
# En Android, cuando el usuario entre a su "Home", llamarás a este GET
@bp_tasks.route('/my-tasks', methods=['GET'])
@permission_required('user') 
def get_my_tasks(user_id: ObjectId):
    try:
        # Buscamos tareas donde 'assigned_to' sea el ID del usuario del token
        # Y que no estén marcadas como borradas (deleted_at)
        query = {
            "assigned_to": user_id, 
            "deleted_at": None
        }
        
        tasks_cursor = db.tasks.find(query)
        tasks_list = list(tasks_cursor)
        
        for t in tasks_list:
            t['id'] = str(t.pop('_id'))
            t['project_id'] = str(t.get('project_id'))
            t['assigned_to'] = str(t.get('assigned_to'))
            # Formateamos fechas para que Android las lea fácil como String
            if t.get('due_date'):
                t['due_date'] = t['due_date'].isoformat()
            if t.get('created_at'):
                t['created_at'] = t['created_at'].isoformat()

        return jsonify(tasks_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- CREAR TAREA DESDE LA APP ---
@bp_tasks.route('/', methods=['POST'])
@permission_required('user')
def crear_tarea(user_id: ObjectId):
    try:
        data = request.get_json()
        
        nueva_tarea = {
            "title": data.get("title"),
            "description": data.get("description"),
            "status": data.get("status", "todo"),
            "priority": data.get("priority", "medium"),
            "project_id": ObjectId(data.get("project_id")),
            "assigned_to": user_id, # La tarea se asigna automáticamente al usuario logueado
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "deleted_at": None
        }
        
        result = db.tasks.insert_one(nueva_tarea)
        return jsonify({"result": "Tarea creada", "id": str(result.inserted_id)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400