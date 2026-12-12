"""Runtime configuration, read from environment variables."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
TOKEN_TTL_MINUTES = int(os.getenv("TOKEN_TTL_MINUTES", "120"))
# Users who register with one of these emails get the admin role.
ADMIN_EMAILS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@example.com").split(",") if e.strip()}
