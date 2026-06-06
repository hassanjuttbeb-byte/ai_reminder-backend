import sys
import os
# Ensure project root is on path so `app` package can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.config import settings
from app.services.email_service import EmailService

print('Using DEFAULT_REMINDER_EMAIL =', settings.DEFAULT_REMINDER_EMAIL)
print('Using AGENT_NAME =', settings.AGENT_NAME)

result = EmailService.send_task_reminder(
    to_email=settings.DEFAULT_REMINDER_EMAIL,
    task_title='Test reminder — task title',
    task_description='This description was captured by the agent and included in the task.',
    agent_name=settings.AGENT_NAME,
)
print('send_task_reminder returned ->', result)
