"""
APScheduler for daily question distribution
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pytz
from app.config import DAILY_QUESTION_TIME, TIMEZONE
from app.utils.database import get_db_context
from app.services.question_service import QuestionService
from app.services.email_service import EmailService
from app.repositories.user_repository import UserRepository
from app.repositories.user_question_repository import UserQuestionRepository
from app.repositories.question_repository import QuestionRepository
from app.utils.logger import logger


class DailyScheduler:
    """Scheduler for daily question distribution and reminders"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=pytz.timezone(TIMEZONE))
        self.email_service = EmailService()
        self._setup_jobs()
    
    def _setup_jobs(self):
        """Setup scheduled jobs"""
        hour, minute = map(int, DAILY_QUESTION_TIME.split(':'))
        
        # Daily question distribution
        self.scheduler.add_job(
            func=self.distribute_daily_questions,
            trigger=CronTrigger(hour=hour, minute=minute, timezone=TIMEZONE),
            id='daily_question_distribution',
            name='Daily Question Distribution',
            replace_existing=True
        )
        
        # Reminder for pending questions (runs at 6 PM)
        self.scheduler.add_job(
            func=self.send_reminders,
            trigger=CronTrigger(hour=18, minute=0, timezone=TIMEZONE),
            id='reminder_check',
            name='Send Reminders',
            replace_existing=True
        )
        
        # Weekly progress summary (Sunday at 8 PM)
        self.scheduler.add_job(
            func=self.send_weekly_summary,
            trigger=CronTrigger(day_of_week='sun', hour=20, minute=0, timezone=TIMEZONE),
            id='weekly_summary',
            name='Weekly Progress Summary',
            replace_existing=True
        )
        
        logger.info("Scheduled jobs configured")
    
    def distribute_daily_questions(self):
        """Distribute daily questions to all active users"""
        logger.info("Starting daily question distribution")
        
        try:
            with get_db_context() as db:
                user_repo = UserRepository(db)
                question_service = QuestionService(db)
                
                active_users = user_repo.get_all_active_users()
                logger.info(f"Found {len(active_users)} active users")
                
                success_count = 0
                for user in active_users:
                    try:
                        # Assign daily question
                        question_data = question_service.assign_daily_question(user.id)
                        
                        if question_data:
                            # Send email
                            email_sent = self.email_service.send_daily_question_email(
                                user.name,
                                user.email,
                                question_data
                            )
                            
                            if email_sent:
                                success_count += 1
                                logger.info(f"Daily question sent to {user.email}")
                            else:
                                logger.warning(f"Failed to send email to {user.email}")
                        else:
                            logger.warning(f"No question available for user {user.id}")
                    
                    except Exception as e:
                        logger.error(f"Error processing user {user.id}: {e}")
                        continue
                
                logger.info(f"Daily question distribution completed: {success_count}/{len(active_users)} emails sent")
        
        except Exception as e:
            logger.error(f"Error in daily question distribution: {e}")
    
    def send_reminders(self):
        """Send reminders for pending questions"""
        logger.info("Starting reminder check")
        
        try:
            with get_db_context() as db:
                user_question_repo = UserQuestionRepository(db)
                user_repo = UserRepository(db)
                question_repo = QuestionRepository(db)
                
                pending_user_questions = user_question_repo.get_questions_needing_reminder()
                
                # Group by user
                user_pending_map = {}
                for uq in pending_user_questions:
                    if uq.user_id not in user_pending_map:
                        user_pending_map[uq.user_id] = []
                    user_pending_map[uq.user_id].append(uq)
                
                logger.info(f"Found {len(user_pending_map)} users with pending questions")
                
                for user_id, pending_list in user_pending_map.items():
                    try:
                        user = user_repo.get_user_by_id(user_id)
                        if not user or not user.is_active:
                            continue
                        
                        # Prepare pending question data
                        pending_data = []
                        for uq in pending_list[:5]:
                            question = question_repo.get_question_by_id(uq.question_id)
                            if question:
                                pending_data.append({
                                    'title': question.title,
                                    'difficulty': question.difficulty,
                                    'problem_link': question.problem_link
                                })
                        
                        if pending_data:
                            # Send reminder email
                            email_sent = self.email_service.send_reminder_email(
                                user.name,
                                user.email,
                                pending_data
                            )
                            
                            if email_sent:
                                # Mark reminders as sent
                                for uq in pending_list:
                                    user_question_repo.mark_reminder_sent(uq.id)
                                logger.info(f"Reminder sent to {user.email}")
                    
                    except Exception as e:
                        logger.error(f"Error sending reminder to user {user_id}: {e}")
                        continue
                
                logger.info("Reminder check completed")
        
        except Exception as e:
            logger.error(f"Error in reminder check: {e}")
    
    def send_weekly_summary(self):
        """Send weekly progress summary to all active users"""
        logger.info("Starting weekly summary distribution")
        
        try:
            with get_db_context() as db:
                user_repo = UserRepository(db)
                question_service = QuestionService(db)
                
                active_users = user_repo.get_all_active_users()
                
                for user in active_users:
                    try:
                        # Get user progress
                        progress_data = question_service.get_user_progress(user.id)
                        
                        if progress_data:
                            # Send weekly summary email
                            email_sent = self.email_service.send_weekly_summary_email(
                                user.name,
                                user.email,
                                progress_data
                            )
                            
                            if email_sent:
                                logger.info(f"Weekly summary sent to {user.email}")
                    
                    except Exception as e:
                        logger.error(f"Error sending weekly summary to user {user.id}: {e}")
                        continue
                
                logger.info("Weekly summary distribution completed")
        
        except Exception as e:
            logger.error(f"Error in weekly summary distribution: {e}")
    
    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler started")
    
    def shutdown(self):
        """Shutdown the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
    
    def get_jobs(self):
        """Get list of scheduled jobs"""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run_time': str(job.next_run_time) if job.next_run_time else None
            })
        return jobs


# Global scheduler instance
scheduler = DailyScheduler()
