# DSA Daily Question Agent

A lightweight, automated system that delivers daily Data Structures and Algorithms questions to users via email, sourced from Striver's A2Z DSA Sheet.

## Features

- **Automated Question Distribution**: Daily DSA questions sent every morning at 8:00 AM
- **Smart Topic Progression**: Questions follow ordered topic progression instead of random selection
- **Weekly Difficulty Distribution**: 45% Easy, 35% Medium, 20% Hard
- **Streak Tracking**: Monitor user consistency with current and longest streak tracking
- **Progress Analytics**: Comprehensive progress tracking and completion rates
- **Reminder System**: Automatic reminders for pending questions
- **Weekly Summary**: Progress reports delivered every Sunday
- **RESTful API**: Clean API endpoints for all operations
- **Email Automation**: Beautiful HTML email templates

## Tech Stack

- **Backend Framework**: FastAPI
- **Database**: SQLite with SQLAlchemy ORM
- **Task Scheduling**: APScheduler
- **Web Scraping**: BeautifulSoup4
- **Email**: SMTP (Gmail/other providers)

## Project Structure

```
Automatic_Agent/
├── app/
│   ├── models/              # SQLAlchemy database models
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── question.py
│   │   └── user_question.py
│   ├── repositories/        # Data access layer
│   │   ├── user_repository.py
│   │   ├── question_repository.py
│   │   └── user_question_repository.py
│   ├── services/            # Business logic layer
│   │   ├── user_service.py
│   │   ├── question_service.py
│   │   └── email_service.py
│   ├── routes/              # API endpoints
│   │   ├── users.py
│   │   ├── questions.py
│   │   └── admin.py
│   ├── scheduler/           # APScheduler jobs
│   │   └── daily_scheduler.py
│   ├── scraper/             # Web scraping
│   │   └── striver_scraper.py
│   ├── utils/               # Utility modules
│   │   ├── database.py
│   │   └── logger.py
│   └── config.py            # Configuration settings
├── data/                    # SQLite database storage
├── logs/                    # Application logs
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md                # Documentation
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Gmail account (or other SMTP provider)

### Setup Steps

1. **Clone or download the repository**

```bash
cd Automatic_Agent
```

2. **Create and activate virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Copy `.env.example` to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env`:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=your_email@gmail.com
```

**Note**: For Gmail, you need to create an [App Password](https://support.google.com/accounts/answer/185833).

5. **Initialize database and scrape questions**

```bash
python -c "from app.utils.database import init_db; init_db()"
python -c "from app.utils.database import get_db_context; from app.scraper.striver_scraper import scrape_and_save; from app.utils.database import get_db_context; [scrape_and_save(db) for db in [next(get_db_context().__enter__())]]"
```

Or use the API endpoint after starting the server:
```bash
curl -X POST http://localhost:8000/api/v1/admin/scrape-questions
```

## Running the Application

### Start the server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## API Endpoints

### User Management

- **POST** `/api/v1/users/register` - Register a new user
- **GET** `/api/v1/users/{user_id}` - Get user details
- **GET** `/api/v1/users/` - Get all active users

### Question Management

- **GET** `/api/v1/questions/today/{user_id}` - Get today's question
- **POST** `/api/v1/questions/complete/{user_id}/{question_id}` - Mark question as completed
- **POST** `/api/v1/questions/pending/{user_id}/{question_id}` - Mark question as pending
- **GET** `/api/v1/questions/progress/{user_id}` - Get user progress
- **GET** `/api/v1/questions/streak/{user_id}` - Get user streak

### Admin

- **POST** `/api/v1/admin/scrape-questions` - Manually trigger question scraping
- **POST** `/api/v1/admin/distribute-questions` - Manually trigger question distribution
- **POST** `/api/v1/admin/send-reminders` - Manually send reminders
- **GET** `/api/v1/admin/scheduler-jobs` - View scheduled jobs
- **GET** `/api/v1/admin/health` - System health check

## Usage Examples

### Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe"
  }'
```

### Get Today's Question

```bash
curl "http://localhost:8000/api/v1/questions/today/1"
```

### Mark Question as Completed

```bash
curl -X POST "http://localhost:8000/api/v1/questions/complete/1/1"
```

### Get User Progress

```bash
curl "http://localhost:8000/api/v1/questions/progress/1"
```

## Scheduled Jobs

The system automatically runs the following scheduled tasks:

1. **Daily Question Distribution** - 8:00 AM (IST)
   - Assigns and emails new questions to all active users

2. **Reminder Check** - 6:00 PM (IST)
   - Sends reminders for pending questions older than 24 hours

3. **Weekly Summary** - Sunday 8:00 PM (IST)
   - Sends weekly progress reports to all users

## Configuration

Edit `app/config.py` to customize:

- **Scheduler times**: Change `DAILY_QUESTION_TIME`
- **Timezone**: Update `TIMEZONE`
- **Difficulty distribution**: Modify `DIFFICULTY_DISTRIBUTION`
- **Scraper URL**: Update `STRIVER_SHEET_URL`

## Email Templates

The system includes three beautifully designed HTML email templates:

1. **Daily Question Email** - Morning question delivery with problem details
2. **Reminder Email** - Pending questions reminder
3. **Weekly Summary Email** - Progress statistics and achievements

## Database Schema

### Users Table
- `id`, `email`, `name`, `is_active`
- `current_streak`, `longest_streak`, `total_completed`
- `created_at`, `updated_at`

### Questions Table
- `id`, `title`, `topic`, `difficulty`
- `order_index`, `problem_link`, `platform`
- `created_at`

### UserQuestions Table
- `id`, `user_id`, `question_id`, `status`
- `assigned_date`, `completed_date`, `reminder_sent`
- `created_at`, `updated_at`

## Logging

Logs are stored in `logs/app.log` with the following levels:
- **INFO**: General application flow
- **WARNING**: Non-critical issues
- **ERROR**: Error conditions
- **DEBUG**: Detailed debugging information

## Scaling Considerations

This system is designed for ~10 users but can scale:

- **More users**: Switch from SQLite to PostgreSQL/MySQL
- **Performance**: Add Redis caching
- **Reliability**: Implement message queues (Celery/RabbitMQ)
- **Deployment**: Use Docker and container orchestration

## Troubleshooting

### Email not sending

- Verify SMTP credentials in `.env`
- For Gmail, ensure "Less secure app access" is enabled or use App Passwords
- Check firewall settings for SMTP port

### Scheduler not running

- Check logs for errors: `tail -f logs/app.log`
- Verify timezone settings in `config.py`
- Ensure scheduler is started in `main.py`

### Database errors

- Delete `data/dsa_agent.db` and reinitialize
- Check file permissions on data directory

## Development

### Adding new features

1. Models: Add to `app/models/`
2. Repositories: Add to `app/repositories/`
3. Services: Add business logic to `app/services/`
4. Routes: Add endpoints to `app/routes/`

### Testing

```bash
# Install pytest
pip install pytest pytest-asyncio httpx

# Run tests (coming soon)
pytest
```

## Contributing

This is a personal/small group project, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - feel free to use and modify for your needs.

## Support

For issues or questions:
- Check the logs in `logs/app.log`
- Review API documentation at `/docs`
- Open an issue on GitHub

## Acknowledgments

- **Striver's A2Z DSA Sheet**: Source of curated DSA problems
- **FastAPI**: Modern Python web framework
- **Community**: All open-source contributors

---

**Happy Coding! 🚀**

Keep solving, keep growing!
