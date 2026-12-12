from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import LoginIn, RegisterIn, TokenOut, UserOut
from ..security import create_token
from ..services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    return auth_service.register(db, body.name, body.email, body.password)


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = auth_service.authenticate(db, body.email, body.password)
    return TokenOut(access_token=create_token(user.id, user.role), user=UserOut.model_validate(user))
