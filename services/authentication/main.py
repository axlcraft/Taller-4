from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
import os
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Authentication Service")

# MongoDB connection
DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://auth-db:27017/auth_db")
client = MongoClient(DATABASE_URL)
db = client.auth_db

class User(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None
    is_medical_professional: bool = False

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None
    is_medical_professional: bool = False

@app.get("/")
def read_root():
    return {"message": "Servicio de autenticación en funcionamiento"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/users", response_model=User)
def create_user(user: UserCreate):
    # Check if user already exists
    existing_user = db.users.find_one({"$or": [{"username": user.username}, {"email": user.email}]})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    # Create user document
    user_doc = {
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "is_medical_professional": user.is_medical_professional,
        "password_hash": user.password  # In production, this should be hashed
    }
    
    result = db.users.insert_one(user_doc)
    
    return User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_medical_professional=user.is_medical_professional
    )

@app.get("/users/{username}", response_model=User)
def get_user(username: str):
    user = db.users.find_one({"username": username})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        username=user["username"],
        email=user["email"],
        full_name=user.get("full_name"),
        is_medical_professional=user.get("is_medical_professional", False)
    )

