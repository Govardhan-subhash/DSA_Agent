"""
Script to register multiple users at once
"""
from app.utils.database import get_db_context
from app.services.user_service import UserService
from app.utils.logger import logger

# ========================================
# ADD YOUR 10 MEMBERS HERE
# ========================================
USERS = [
    {"email": "govardhanasubhashmeda@gmail.com", "name": "Govardhan"},
   {"email": "sakethnarkidimilli1234@gmail.com", "name": "saketh"},
   {"email": "Svamshichow@gmail.com", "name": "vamshi"},
   {"email": "praneethnamburi2003@gmail.com", "name": "praneeth"},
   {"email": "vinaysiddha19@gmail.com", "name": "vinay"},
   {"email": "madasumanichandug2@gmail.com", "name": "chandu"},
   {"email": "srinivasoduri5@gmail.com", "name": "srin"}
]


def register_all_users():
    """Register all users from the list"""
    print("=" * 50)
    print("Registering Users")
    print("=" * 50)
    
    success_count = 0
    error_count = 0
    
    with get_db_context() as db:
        user_service = UserService(db)
        
        for user_data in USERS:
            try:
                user = user_service.create_user(
                    email=user_data["email"],
                    name=user_data["name"]
                )
                print(f"✓ Registered: {user_data['name']} ({user_data['email']})")
                success_count += 1
            except ValueError as e:
                print(f"✗ Already exists: {user_data['email']}")
                error_count += 1
            except Exception as e:
                print(f"✗ Failed: {user_data['email']} - {str(e)}")
                error_count += 1
    
    print("\n" + "=" * 50)
    print(f"Registration Summary:")
    print(f"  Success: {success_count}")
    print(f"  Already Exists/Errors: {error_count}")
    print("=" * 50)
    
    if success_count > 0:
        print("\n✓ Users will start receiving daily questions automatically!")
        print(f"  Next scheduled send: Check /api/v1/admin/scheduler-jobs")
        print(f"\nTo manually trigger question distribution:")
        print(f"  curl -X POST http://localhost:8000/api/v1/admin/distribute-questions")


if __name__ == "__main__":
    register_all_users()
