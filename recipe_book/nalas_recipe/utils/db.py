import os
from pymongo import MongoClient
import gridfs
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/nalas_recipe")
client = MongoClient(MONGO_URI)
db = client.get_database()
fs = gridfs.GridFS(db)

def get_db():
    return db

def get_fs():
    return fs
