import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from dotenv import load_dotenv
load_dotenv()
from app.utils.database import init_db, SessionLocal
from app.models.user import User
from app.models.user_question import UserQuestion

init_db()
db = SessionLocal()
try:
    test_user = db.query(User).filter(User.email == "test_user_temp@example.com").first()
    if test_user:
        db.query(UserQuestion).filter(UserQuestion.user_id == test_user.id).delete()
        db.delete(test_user)
        db.commit()
        print(f"Removed test user (ID: {test_user.id})")
    else:
        print("Test user not found, nothing to remove.")

    active = db.query(User).filter(User.is_active == True).all()
    print(f"\nActive users ({len(active)}):")
    for u in active:
        print(f"  - {u.name}  ({u.email})")
finally:
    db.close()
