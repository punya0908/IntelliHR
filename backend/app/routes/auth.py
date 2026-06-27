from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import LoginPayload, UserRegisterPayload, TokenSchema, UserClaimsResponse
from app.security import hash_password, verify_password, create_access_token, get_current_user_claims

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserClaimsResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterPayload, db: Session = Depends(get_db)):
    """Registers a new user account."""
    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email address already registered"
        )
    
    new_user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        first_name=payload.first_name,
        last_name=payload.last_name,
        role=payload.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=TokenSchema)
def login_user(payload: LoginPayload, db: Session = Depends(get_db)):
    """Logs in a user and returns an access token."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_data = {
        "id": str(user.id),
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role
    }
    access_token = create_access_token(data=token_data)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserClaimsResponse)
def get_me(claims: dict = Depends(get_current_user_claims)):
    """Returns the current user's profile claims from token payload."""
    return {
        "id": claims.get("id"),
        "email": claims.get("email"),
        "first_name": claims.get("first_name"),
        "last_name": claims.get("last_name"),
        "role": claims.get("role")
    }
