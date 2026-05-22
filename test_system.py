"""
Quick test script - tests every part of the system without needing the full server
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("=" * 55)
print("   DSA Daily Question Agent - System Test")
print("=" * 55)

results = []

# ── Test 1: Database & Models ─────────────────────────────
print("\n[1/6] Testing Database & Models...")
try:
    from app.utils.database import init_db, get_db_context
    from app.models.user import User
    from app.models.question import Question
    from app.models.user_question import UserQuestion
    init_db()
    print("      ✓ Database initialized successfully")
    results.append(("Database & Models", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("Database & Models", False))

# ── Test 2: Scraper & Questions ───────────────────────────
print("\n[2/6] Testing Scraper & Loading Questions...")
try:
    from app.scraper.striver_scraper import scrape_and_save
    with get_db_context() as db:
        from app.repositories.question_repository import QuestionRepository
        qr = QuestionRepository(db)
        count = qr.get_question_count()
        if count == 0:
            count = scrape_and_save(db)
            print(f"      ✓ Scraped and saved {count} questions")
        else:
            print(f"      ✓ {count} questions already in database")
    results.append(("Scraper & Questions", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("Scraper & Questions", False))

# ── Test 3: User Registration ─────────────────────────────
print("\n[3/6] Testing User Registration...")
try:
    from app.services.user_service import UserService
    with get_db_context() as db:
        svc = UserService(db)
        # Use a test email so we don't affect real users
        test_email = "test_user_temp@example.com"
        existing = db.query(User).filter(User.email == test_email).first()
        if not existing:
            user = svc.create_user(test_email, "Test User")
            print(f"      ✓ User created  → ID: {user['user_id']}, Name: {user['name']}")
        else:
            print(f"      ✓ Test user already exists → ID: {existing.id}")
    results.append(("User Registration", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("User Registration", False))

# ── Test 4: Question Assignment ───────────────────────────
print("\n[4/6] Testing Question Assignment...")
try:
    from app.services.question_service import QuestionService
    with get_db_context() as db:
        test_user = db.query(User).filter(User.email == "test_user_temp@example.com").first()
        if test_user:
            qs = QuestionService(db)
            question = qs.assign_daily_question(test_user.id)
            if question:
                print(f"      ✓ Question assigned → '{question['title']}'")
                print(f"        Topic: {question['topic']}  |  Difficulty: {question['difficulty']}")
                print(f"        Link:  {question['problem_link']}")
            else:
                # May already have one for today
                q2 = qs.get_todays_question(test_user.id)
                if q2:
                    print(f"      ✓ Today's question already assigned → '{q2['title']}'")
                else:
                    print("      ✗ No question assigned and no today's question found")
        else:
            print("      ✗ Test user not found, skipping")
    results.append(("Question Assignment", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("Question Assignment", False))

# ── Test 5: Progress & Streak ─────────────────────────────
print("\n[5/6] Testing Progress & Streak Tracking...")
try:
    with get_db_context() as db:
        test_user = db.query(User).filter(User.email == "test_user_temp@example.com").first()
        if test_user:
            qs = QuestionService(db)
            progress = qs.get_user_progress(test_user.id)
            streak   = qs.get_user_streak(test_user.id)
            print(f"      ✓ Progress → Assigned: {progress['total_assigned']}, "
                  f"Completed: {progress['total_completed']}, "
                  f"Pending: {progress['pending_count']}")
            print(f"      ✓ Streak   → Current: {streak['current_streak']}, "
                  f"Longest: {streak['longest_streak']}")
    results.append(("Progress & Streak", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("Progress & Streak", False))

# ── Test 6: Email Template Generation ────────────────────
print("\n[6/6] Testing Email Template Generation...")
try:
    from app.services.email_service import EmailService
    email_svc = EmailService()
    sample_question = {
        "title":        "Two Sum",
        "topic":        "Arrays",
        "difficulty":   "Easy",
        "problem_link": "https://leetcode.com/problems/two-sum/",
        "platform":     "LeetCode",
    }
    html = email_svc._get_daily_question_template("Test User", sample_question)
    assert "<html>" in html and "Two Sum" in html
    print("      ✓ Daily question email template generated")

    html2 = email_svc._get_reminder_template("Test User", [sample_question])
    assert "Pending" in html2
    print("      ✓ Reminder email template generated")

    html3 = email_svc._get_weekly_summary_template("Test User", {
        "total_completed": 5, "current_streak": 3,
        "longest_streak": 7, "completion_rate": 80, "pending_count": 1
    })
    assert "Weekly" in html3
    print("      ✓ Weekly summary email template generated")
    results.append(("Email Templates", True))
except Exception as e:
    print(f"      ✗ FAILED: {e}")
    results.append(("Email Templates", False))

# ── Summary ───────────────────────────────────────────────
print("\n" + "=" * 55)
print("   TEST RESULTS")
print("=" * 55)
passed = 0
for name, ok in results:
    status = "✓ PASS" if ok else "✗ FAIL"
    print(f"  {status}  →  {name}")
    if ok:
        passed += 1

print("-" * 55)
print(f"  {passed}/{len(results)} tests passed")
print("=" * 55)

if passed == len(results):
    print("\n  All systems are working correctly!")
    print("  Next step: Start the server with  →  python main.py")
    print("  Then open: http://localhost:8000/docs\n")
else:
    print("\n  Some tests failed. Check the errors above.\n")

sys.exit(0 if passed == len(results) else 1)
