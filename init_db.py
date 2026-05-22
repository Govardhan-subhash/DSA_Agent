"""
Database initialization script
"""
from app.utils.database import init_db, get_db_context
from app.scraper.striver_scraper import scrape_and_save
from app.utils.logger import logger


def initialize_database():
    """Initialize database and load questions"""
    print("=" * 50)
    print("DSA Daily Question Agent - Database Setup")
    print("=" * 50)
    
    # Initialize database schema
    print("\n[1/2] Creating database tables...")
    try:
        init_db()
        print("✓ Database tables created successfully")
    except Exception as e:
        print(f"✗ Failed to create tables: {e}")
        return
    
    # Scrape and load questions
    print("\n[2/2] Loading DSA questions...")
    try:
        with get_db_context() as db:
            count = scrape_and_save(db)
            print(f"✓ Loaded {count} questions successfully")
    except Exception as e:
        print(f"✗ Failed to load questions: {e}")
        logger.error(f"Question loading failed: {e}")
        return
    
    print("\n" + "=" * 50)
    print("Setup completed successfully! 🎉")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Configure .env file with your email settings")
    print("2. Run: python main.py")
    print("3. Open: http://localhost:8000/docs")
    print("4. Register users and start learning!")
    print("\n")


if __name__ == "__main__":
    initialize_database()
