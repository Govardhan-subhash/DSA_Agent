# Quick Start Guide

Get your DSA Daily Question Agent up and running in 5 minutes!

## Prerequisites

- Python 3.9+
- Gmail account (for sending emails)

## Setup in 5 Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Email Settings

Create a `.env` file:

```bash
# Copy the example
cp .env.example .env
```

Edit `.env` with your Gmail credentials:

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=your_email@gmail.com
```

**Get Gmail App Password**: https://support.google.com/accounts/answer/185833

### 3. Start the Application

```bash
python main.py
```

The server will start at `http://localhost:8000`

### 4. Load Questions

Open your browser and visit:

```
http://localhost:8000/docs
```

In the Swagger UI:
1. Go to **Admin** section
2. Try the `POST /api/v1/admin/scrape-questions` endpoint
3. Click "Execute"

This will load sample DSA questions into the database.

### 5. Register Your First User

In Swagger UI:
1. Go to **Users** section
2. Try the `POST /api/v1/users/register` endpoint
3. Enter:
   ```json
   {
     "email": "your_email@gmail.com",
     "name": "Your Name"
   }
   ```
4. Click "Execute"

## Test the System

### Get Today's Question

```bash
curl http://localhost:8000/api/v1/questions/today/1
```

### Manually Trigger Question Distribution

```bash
curl -X POST http://localhost:8000/api/v1/admin/distribute-questions
```

This will send emails to all registered users!

### Check Your Progress

```bash
curl http://localhost:8000/api/v1/questions/progress/1
```

### Mark Question as Completed

```bash
curl -X POST http://localhost:8000/api/v1/questions/complete/1/1
```

## Scheduled Jobs

The system automatically runs:

- **8:00 AM**: Daily question distribution
- **6:00 PM**: Reminder for pending questions
- **Sunday 8:00 PM**: Weekly progress summary

## Next Steps

1. **Add more users**: Use the registration endpoint
2. **Customize schedule**: Edit `app/config.py`
3. **Add more questions**: Scrape from Striver's sheet or add manually
4. **Monitor logs**: Check `logs/app.log`

## Troubleshooting

### Emails not sending?

- Double-check your Gmail credentials
- Ensure 2FA is enabled and you're using an App Password
- Check `logs/app.log` for errors

### Scheduler not working?

- Verify timezone in `app/config.py`
- Check scheduler status: `http://localhost:8000/api/v1/admin/scheduler-jobs`

### Questions not loading?

- Try the scraper endpoint again
- Check internet connection
- View logs for scraping errors

## Support

- Documentation: `README.md`
- API Docs: http://localhost:8000/docs
- Logs: `logs/app.log`

---

Happy coding! 🚀
