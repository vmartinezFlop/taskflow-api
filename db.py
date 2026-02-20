from pymongo import MongoClient
import config

client = MongoClient(config.MONGODB_CONNECTION_STRING)
# Según tu JSON, el nombre de la base de datos es taskflow_db
db = client.taskflow_db