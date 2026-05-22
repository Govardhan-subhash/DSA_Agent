# System Architecture

## Overview

The DSA Daily Question Agent follows a clean, layered architecture pattern designed for maintainability, scalability, and ease of understanding.

## Architecture Layers

```
┌─────────────────────────────────────────────┐
│            API Layer (FastAPI)              │
│         Routes & Request Handlers           │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│           Service Layer                     │
│      Business Logic & Orchestration         │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│        Repository Layer                     │
│      Data Access & Persistence              │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│         Database (SQLite)                   │
│       Users, Questions, UserQuestions       │
└─────────────────────────────────────────────┘
```

## Component Breakdown

### 1. Models (`app/models/`)

**Purpose**: Define database schema and ORM mappings

- `User`: User information and statistics
- `Question`: DSA problem details
- `UserQuestion`: Tracks user progress on questions

**Design Pattern**: Active Record (SQLAlchemy ORM)

### 2. Repositories (`app/repositories/`)

**Purpose**: Encapsulate database operations

- `UserRepository`: CRUD operations for users
- `QuestionRepository`: Question data access
- `UserQuestionRepository`: User progress tracking

**Design Pattern**: Repository Pattern

**Benefits**:
- Decouples business logic from data access
- Makes testing easier (can mock repositories)
- Centralizes database queries

### 3. Services (`app/services/`)

**Purpose**: Implement business logic

- `UserService`: User management
- `QuestionService`: Question assignment, progress tracking, streaks
- `EmailService`: Email composition and delivery

**Design Pattern**: Service Layer Pattern

**Benefits**:
- Encapsulates complex business rules
- Orchestrates multiple repositories
- Reusable across different API endpoints

### 4. Routes (`app/routes/`)

**Purpose**: HTTP API endpoints

- `users.py`: User registration and retrieval
- `questions.py`: Question operations and progress
- `admin.py`: System administration

**Design Pattern**: MVC Controller Pattern

**Benefits**:
- Clean separation of concerns
- Easy to add new endpoints
- Follows RESTful conventions

### 5. Scheduler (`app/scheduler/`)

**Purpose**: Automated task execution

- Daily question distribution
- Reminder emails
- Weekly summaries

**Technology**: APScheduler with cron triggers

**Benefits**:
- Reliable job scheduling
- Timezone-aware
- Background execution

### 6. Scraper (`app/scraper/`)

**Purpose**: Extract questions from Striver's sheet

- Web scraping with BeautifulSoup
- Data normalization
- Fallback sample data

**Design Pattern**: Adapter Pattern

**Benefits**:
- Isolates external dependencies
- Easy to switch data sources
- Graceful fallback mechanism

### 7. Utils (`app/utils/`)

**Purpose**: Shared utilities

- Database session management
- Logging configuration
- Common helpers

## Data Flow

### Daily Question Distribution Flow

```
1. Scheduler triggers at 8:00 AM
   ↓
2. Gets all active users from UserRepository
   ↓
3. For each user:
   - QuestionService assigns next question
   - Updates UserQuestion table
   ↓
4. EmailService sends question email
   ↓
5. Logs success/failure
```

### Question Completion Flow

```
1. User submits completion via API
   ↓
2. Route validates request
   ↓
3. QuestionService:
   - Marks question as completed
   - Updates user statistics
   - Recalculates streak
   ↓
4. Returns updated status
```

## Design Principles

### 1. Separation of Concerns

Each layer has a specific responsibility:
- **Routes**: Handle HTTP
- **Services**: Business logic
- **Repositories**: Data access
- **Models**: Data structure

### 2. Dependency Injection

Database sessions are injected:
```python
def get_user(user_id: int, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.get_user(user_id)
```

### 3. Single Responsibility

Each class/module has one reason to change:
- `EmailService` only handles emails
- `QuestionRepository` only accesses question data

### 4. Open/Closed Principle

Easy to extend without modifying existing code:
- Add new routes without changing services
- Add new services without changing repositories

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    total_completed INTEGER DEFAULT 0,
    created_at DATETIME,
    updated_at DATETIME
);
```

### Questions Table
```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    order_index INTEGER NOT NULL,
    problem_link TEXT NOT NULL,
    platform TEXT NOT NULL,
    created_at DATETIME
);
```

### UserQuestions Table
```sql
CREATE TABLE user_questions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    question_id INTEGER REFERENCES questions(id),
    status TEXT DEFAULT 'pending',
    assigned_date DATETIME,
    completed_date DATETIME,
    reminder_sent BOOLEAN DEFAULT FALSE,
    created_at DATETIME,
    updated_at DATETIME
);
```

## Scalability Considerations

### Current Design (10 users)

- SQLite: Sufficient for lightweight usage
- In-process scheduler: No external dependencies
- Direct SMTP: Simple email delivery

### Scaling to 100+ Users

- **Database**: Migrate to PostgreSQL
- **Caching**: Add Redis for frequent queries
- **Task Queue**: Use Celery for email jobs
- **Monitoring**: Add Prometheus/Grafana

### Scaling to 1000+ Users

- **Microservices**: Split into user, question, email services
- **Message Queue**: RabbitMQ/Kafka for async processing
- **Load Balancing**: Multiple API instances
- **CDN**: Static content delivery
- **Database**: Read replicas, connection pooling

## Security Considerations

1. **Environment Variables**: Sensitive data in `.env`
2. **Email Credentials**: Never commit to version control
3. **Input Validation**: Pydantic models validate all inputs
4. **SQL Injection**: Protected by SQLAlchemy ORM
5. **CORS**: Configurable origin restrictions

## Testing Strategy

### Unit Tests
- Test each repository independently
- Mock database for service tests
- Test business logic in isolation

### Integration Tests
- Test API endpoints end-to-end
- Use test database
- Verify scheduler jobs

### Example Test Structure
```python
def test_user_registration():
    # Arrange
    user_data = {"email": "test@test.com", "name": "Test"}
    
    # Act
    response = client.post("/api/v1/users/register", json=user_data)
    
    # Assert
    assert response.status_code == 200
    assert response.json()["email"] == "test@test.com"
```

## Deployment Options

### 1. Basic VPS (DigitalOcean, Linode)
```bash
# Install dependencies
sudo apt update && sudo apt install python3 python3-pip

# Clone repo and setup
git clone <repo>
cd Automatic_Agent
pip3 install -r requirements.txt

# Setup service
sudo systemctl enable dsa-agent
sudo systemctl start dsa-agent
```

### 2. Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### 3. Heroku/Railway
- Procfile: `web: python main.py`
- Automatic deployments from Git

## Monitoring & Logging

### Logging Levels
- **INFO**: Normal operations
- **WARNING**: Recoverable issues
- **ERROR**: Critical failures

### Log Locations
- Console: Real-time output
- File: `logs/app.log`

### Key Metrics to Monitor
- Email delivery success rate
- User engagement (completion rate)
- Scheduler job execution
- API response times

## Future Enhancements

1. **Web Dashboard**: React/Vue.js frontend
2. **Mobile App**: React Native companion
3. **Slack Integration**: Questions via Slack
4. **Gamification**: Badges, leaderboards
5. **Analytics**: Advanced progress tracking
6. **Multi-language**: i18n support
7. **Custom Schedules**: Per-user timing
8. **Question Difficulty AI**: Adaptive difficulty

---

This architecture balances simplicity for small-scale deployment with patterns that support future growth.
