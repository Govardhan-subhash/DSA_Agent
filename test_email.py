"""
SMTP test - sends a real sample question email to every registered user.
Run:  python test_email.py
"""
import sys, io, smtplib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

from app.utils.database import init_db, SessionLocal
from app.models.user import User
from app.models.question import Question
from app.services.email_service import EmailService
from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, FROM_EMAIL

print("=" * 55)
print("   DSA Agent - SMTP Email Test")
print("=" * 55)

# ── Step 1: Show config ───────────────────────────────────
print("\n[1/4] SMTP Configuration:")
print(f"      Host : {SMTP_HOST}")
print(f"      Port : {SMTP_PORT}")
print(f"      User : {SMTP_USER}")

# ── Step 2: Test raw SMTP connection ──────────────────────
print("\n[2/4] Testing SMTP Connection...")
try:
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SMTP_USER, SMTP_PASSWORD)
    print("      PASS - SMTP login successful!")
except smtplib.SMTPAuthenticationError:
    print("      FAIL - Wrong email or App Password!")
    print("      Fix: Open .env and update SMTP_PASSWORD")
    sys.exit(1)
except Exception as e:
    print(f"      FAIL - {e}")
    sys.exit(1)

# ── Step 3: Load users + question inside single session ───
print("\n[3/4] Loading users and sample question from DB...")
init_db()
db = SessionLocal()

try:
    users    = db.query(User).filter(User.is_active == True).all()
    question = db.query(Question).order_by(Question.order_index).first()

    if not users:
        print("      No users found. Run: python register_users.py")
        db.close()
        sys.exit(1)

    if not question:
        print("      No questions found. Run: python seed_questions.py")
        db.close()
        sys.exit(1)

    # Copy all data out as plain dicts while session is open
    user_list = [{"name": u.name, "email": u.email} for u in users]
    question_data = {
        "title":        question.title,
        "topic":        question.topic,
        "difficulty":   question.difficulty,
        "problem_link": question.problem_link,
        "platform":     question.platform,
    }
finally:
    db.close()

print(f"      {len(user_list)} users found")
print(f"      Question: '{question_data['title']}' | {question_data['difficulty']} | {question_data['topic']}")

# ── Step 4: Send to every user ────────────────────────────
print("\n[4/4] Sending emails...")
email_svc = EmailService()
passed, failed = 0, 0

for user in user_list:
    ok = email_svc.send_daily_question_email(user["name"], user["email"], question_data)
    status = "SENT" if ok else "FAIL"
    print(f"      {status}  ->  {user['name']}  ({user['email']})")
    if ok:
        passed += 1
    else:
        failed += 1

# ── Result ────────────────────────────────────────────────
print("\n" + "=" * 55)
print(f"   {passed} sent  |  {failed} failed  (total: {len(user_list)})")
print("=" * 55)

if failed == 0:
    print("\n   All emails delivered!")
    print("   Check inboxes (and spam folder) now.")
    print("\n   SMTP is confirmed working.")
    print("   Next: python register_users.py  then  python main.py\n")
else:
    print("\n   Some failed - check logs/app.log for details.\n")

sys.exit(0 if failed == 0 else 1)
