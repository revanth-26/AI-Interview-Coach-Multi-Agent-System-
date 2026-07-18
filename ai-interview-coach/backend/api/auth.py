from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import UserResponse, StatusResponse
from models.models import User
from middleware.auth_middleware import verify_firebase_token

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(db: Session = Depends(get_db), token_data: dict = Depends(verify_firebase_token)):
    # Retrieve user credentials verified by Firebase
    user_id = token_data.get("uid")
    email = token_data.get("email")

    if not user_id or not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token data: missing uid or email"
        )

    # Check if user already exists
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    new_user = User(id=user_id, email=email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=StatusResponse)
def login(db: Session = Depends(get_db), token_data: dict = Depends(verify_firebase_token)):
    # Retrieve user credentials verified by Firebase
    user_id = token_data.get("uid")
    email = token_data.get("email")

    if not user_id or not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token data: missing uid or email"
        )

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        # Create user profile implicitly if not yet recorded locally
        new_user = User(id=user_id, email=email)
        db.add(new_user)
        db.commit()
    
    return {"status": "success", "message": "Login successful"}

