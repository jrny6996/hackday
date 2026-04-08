import os
from datetime import datetime, timezone

import bcrypt
from database import Base, SessionLocal, engine, get_db
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from locations.bootstrap import seed_locations_if_empty
from locations.router import router as locations_router
from models import User
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from security import create_access_token, secured
from sqlalchemy import text
from sqlalchemy.orm import Session


class UserRegistration(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)
    display_name: str = Field(min_length=1, max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    display_name: str
    created_at: datetime
    last_login_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


def hash_password(raw_password: str) -> str:
    return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(raw_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(raw_password.encode("utf-8"), password_hash.encode("utf-8"))


app = FastAPI(title="Hackday Auth API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(locations_router)


@app.on_event("startup")
def startup():
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    Base.metadata.create_all(bind=engine)
    if os.getenv("LOCATION_STORE", "pgvector").lower() == "pgvector":
        seed_locations_if_empty(SessionLocal)


@app.post("/api/users", response_model=UserResponse, status_code=201)
def register_user(payload: UserRegistration, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")

    user = User(
        email=payload.email,
        display_name=payload.display_name,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/api/users/login", response_model=LoginResponse)
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return LoginResponse(access_token=create_access_token(user), user=user)


@app.patch("/api/users/last-login", response_model=UserResponse)
@secured
def patch_last_login(request: Request, db: Session = Depends(get_db)):
    user = db.get(User, request.state.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return user
