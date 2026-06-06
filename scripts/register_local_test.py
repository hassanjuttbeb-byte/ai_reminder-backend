import sys
from pathlib import Path

# Ensure project root is on sys.path so `app` package imports work when running scripts
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal, engine
from app.models import Base
from app.schemas.auth import UserRegister
from app.services.user_service import UserService

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    user_in = UserRegister(email='test+probe2@example.com', password='Password123!')
    user = UserService.register_user(db, user_in)
    print('RESULT:', user)
except Exception as e:
    import traceback
    traceback.print_exc()
finally:
    db.close()
