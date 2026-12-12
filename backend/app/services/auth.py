"""Registration and login rules."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import config
from ..errors import Conflict, Unauthorized
from ..models import User
from ..security import hash_password, verify_password


def register(db: Session, name: str, email: str, password: str) -> User:
    email = email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise Conflict("Email is already registered")
    role = "admin" if email in config.ADMIN_EMAILS else "user"
    user = User(name=name.strip(), email=email, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None or not verify_password(password, user.password_hash):
        raise Unauthorized("Invalid email or password")
    return user
