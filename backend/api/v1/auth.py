from fastapi import APIRouter, Depends, HTTPException, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session, select
import sys
import os

# Add the backend directory to the path to allow absolute imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    # Try absolute imports first (when running as a module from project root or directly)
    from database.db import get_session
    from models.task import User
    from schemas.task import LoginRequest, LoginResponse, SignupRequest, SignupResponse, UserResponse
    from utils.security import verify_password, get_password_hash, create_access_token
except ImportError:
    try:
        # Try relative imports (when running as a module from project root)
        from ..database.db import get_session
        from ..models.task import User
        from ..schemas.task import LoginRequest, LoginResponse, SignupRequest, SignupResponse, UserResponse
        from ..utils.security import verify_password, get_password_hash, create_access_token
    except ImportError:
        # Last resort: direct import
        from backend.database.db import get_session
        from backend.models.task import User
        from backend.schemas.task import LoginRequest, LoginResponse, SignupRequest, SignupResponse, UserResponse
        from backend.utils.security import verify_password, get_password_hash, create_access_token

import uuid

# Initialize rate limiter for this module
limiter = Limiter(key_func=get_remote_address)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=SignupResponse)
@limiter.limit("5/minute")  # 5 signup attempts per minute per IP
async def signup(
    request: Request,
    signup_request: SignupRequest,
    session: Session = Depends(get_session)
):
    """
    Register a new user.
    """
    # Check if user already exists in the database
    existing_user = session.exec(select(User).where(User.email == signup_request.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )

    # Create a new user in the database
    user_id = str(uuid.uuid4())  # Using string ID as per Better Auth compatibility
    hashed_password = get_password_hash(signup_request.password)

    user = User(
        id=user_id,
        email=signup_request.email,
        name=signup_request.name,
        hashed_password=hashed_password
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    # Create JWT token
    token_data = {
        "sub": user.id,
        "email": user.email,
        "name": user.name
    }
    token = create_access_token(data=token_data)

    user_response = UserResponse(
        id=user.id,
        email=user.email,
        name=user.name
    )

    return SignupResponse(
        success=True,
        user=user_response,
        token=token
    )


@router.post("/login", response_model=LoginResponse)
@limiter.limit("10/minute")  # 10 login attempts per minute per IP
async def login(
    request: Request,
    login_request: LoginRequest,
    session: Session = Depends(get_session)
):
    """
    Authenticate a user and return a JWT token.
    """
    # Check if user exists in the database
    user = session.exec(select(User).where(User.email == login_request.email)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Verify password
    if not verify_password(login_request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Create JWT token
    token_data = {
        "sub": user.id,
        "email": user.email,
        "name": user.name
    }
    token = create_access_token(data=token_data)

    user_response = UserResponse(
        id=user.id,
        email=user.email,
        name=user.name
    )

    return LoginResponse(
        success=True,
        user=user_response,
        token=token
    )