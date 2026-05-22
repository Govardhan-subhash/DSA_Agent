"""
Email service for sending notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
from pathlib import Path
from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, FROM_EMAIL
from app.utils.logger import logger


class EmailService:
    """Service for sending emails"""
    
    def __init__(self):
        self.smtp_host = SMTP_HOST
        self.smtp_port = SMTP_PORT
        self.smtp_user = SMTP_USER
        self.smtp_password = SMTP_PASSWORD
        self.from_email = FROM_EMAIL
    
    def send_email(self, to_email: str, subject: str, body_html: str) -> bool:
        """Send an email"""
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            html_part = MIMEText(body_html, 'html')
            msg.attach(html_part)
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    def send_daily_question_email(self, user_name: str, user_email: str, 
                                  question_data: Dict) -> bool:
        """Send daily question email"""
        subject = f"🎯 Your Daily DSA Question - {question_data['title']}"
        
        body = self._get_daily_question_template(user_name, question_data)
        
        return self.send_email(user_email, subject, body)
    
    def send_reminder_email(self, user_name: str, user_email: str, 
                           pending_questions: List[Dict]) -> bool:
        """Send reminder email for pending questions"""
        subject = "⏰ Reminder: Pending DSA Questions"
        
        body = self._get_reminder_template(user_name, pending_questions)
        
        return self.send_email(user_email, subject, body)
    
    def send_weekly_summary_email(self, user_name: str, user_email: str, 
                                  progress_data: Dict) -> bool:
        """Send weekly progress summary email"""
        subject = f"📊 Your Weekly DSA Progress Summary"
        
        body = self._get_weekly_summary_template(user_name, progress_data)
        
        return self.send_email(user_email, subject, body)
    
    def _get_daily_question_template(self, user_name: str, question_data: Dict) -> str:
        """Get HTML template for daily question email"""
        difficulty_colors = {
            'Easy': '#22c55e',
            'Medium': '#f59e0b',
            'Hard': '#ef4444'
        }
        
        color = difficulty_colors.get(question_data['difficulty'], '#6b7280')
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }}
                .content {{
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .question-card {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 20px 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .difficulty {{
                    display: inline-block;
                    padding: 5px 15px;
                    border-radius: 20px;
                    color: white;
                    font-weight: bold;
                    background: {color};
                }}
                .topic {{
                    color: #667eea;
                    font-weight: bold;
                }}
                .cta-button {{
                    display: inline-block;
                    padding: 12px 30px;
                    background: #667eea;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                    font-weight: bold;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 20px;
                    color: #6b7280;
                    font-size: 14px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🎯 Your Daily DSA Challenge</h1>
            </div>
            <div class="content">
                <p>Hi <strong>{user_name}</strong>,</p>
                <p>Here's your DSA question for today. Keep up the momentum! 💪</p>
                
                <div class="question-card">
                    <h2>{question_data['title']}</h2>
                    <p>
                        <span class="topic">📚 Topic: {question_data['topic']}</span><br>
                        <span class="difficulty">{question_data['difficulty']}</span><br>
                        <strong>Platform:</strong> {question_data['platform']}
                    </p>
                    <a href="{question_data['problem_link']}" class="cta-button">
                        Solve Now →
                    </a>
                </div>
                
                <p><strong>💡 Tip:</strong> Take your time to understand the problem before coding. Think about edge cases!</p>
                
                <p>Once you complete this question, mark it as done to maintain your streak.</p>
                
                <p>Happy Coding! 🚀</p>
            </div>
            <div class="footer">
                <p>DSA Daily Question Agent</p>
                <p>Keep learning, keep growing!</p>
            </div>
        </body>
        </html>
        """
    
    def _get_reminder_template(self, user_name: str, pending_questions: List[Dict]) -> str:
        """Get HTML template for reminder email"""
        pending_list = ""
        for q in pending_questions[:5]:
            pending_list += f"""
            <li style="margin: 10px 0;">
                <strong>{q['title']}</strong> 
                <span style="color: #6b7280;">({q['difficulty']})</span>
                <br>
                <a href="{q['problem_link']}" style="color: #667eea;">Solve Now</a>
            </li>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #f59e0b 0%, #ef4444 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }}
                .content {{
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>⏰ Pending Questions Reminder</h1>
            </div>
            <div class="content">
                <p>Hi <strong>{user_name}</strong>,</p>
                <p>You have some pending questions waiting for you. Don't break your streak! 🔥</p>
                
                <h3>Pending Questions:</h3>
                <ul style="list-style: none; padding: 0;">
                    {pending_list}
                </ul>
                
                <p>Remember, consistency is key to mastering DSA. Even solving one question a day makes a huge difference!</p>
                
                <p>You've got this! 💪</p>
            </div>
        </body>
        </html>
        """
    
    def _get_weekly_summary_template(self, user_name: str, progress_data: Dict) -> str:
        """Get HTML template for weekly summary email"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #22c55e 0%, #10b981 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }}
                .content {{
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .stats {{
                    display: flex;
                    justify-content: space-around;
                    margin: 20px 0;
                }}
                .stat-card {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    text-align: center;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    flex: 1;
                    margin: 0 10px;
                }}
                .stat-number {{
                    font-size: 32px;
                    font-weight: bold;
                    color: #667eea;
                }}
                .stat-label {{
                    color: #6b7280;
                    font-size: 14px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📊 Your Weekly Progress</h1>
            </div>
            <div class="content">
                <p>Hi <strong>{user_name}</strong>,</p>
                <p>Here's a summary of your DSA journey this week! 🎉</p>
                
                <div class="stats">
                    <div class="stat-card">
                        <div class="stat-number">{progress_data.get('total_completed', 0)}</div>
                        <div class="stat-label">Total Solved</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{progress_data.get('current_streak', 0)}</div>
                        <div class="stat-label">Current Streak</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{progress_data.get('longest_streak', 0)}</div>
                        <div class="stat-label">Longest Streak</div>
                    </div>
                </div>
                
                <p><strong>Completion Rate:</strong> {progress_data.get('completion_rate', 0)}%</p>
                <p><strong>Pending Questions:</strong> {progress_data.get('pending_count', 0)}</p>
                
                <p>Keep up the great work! Consistency is the key to success. 🚀</p>
                
                <p>See you tomorrow with a new challenge!</p>
            </div>
        </body>
        </html>
        """
