import os
import asyncio
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

from dotenv import load_dotenv
from agents import Agent, Runner, function_tool

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
REMINDER_EMAIL_TO = os.getenv("REMINDER_EMAIL_TO")

def send_email(subject: str, body: str):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = REMINDER_EMAIL_TO

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_USER, EMAIL_PASS)
        smtp.send_message(msg)

@function_tool
async def schedule_email(task: str, when_iso: str) -> str:
    when = datetime.fromisoformat(when_iso)
    delay_seconds = (when - datetime.now()).total_seconds()
    if delay_seconds < 0:
        delay_seconds = 0

    await asyncio.sleep(delay_seconds)

    body = f"Don't forget: {task}\nTime: {when}"
    send_email(subject="Reminder from your AI agent", body=body)
    return f"Email sent for task '{task}' at {when.isoformat()}"

reminder_agent = Agent(
    name="Reminder agent",
    instructions=(
        "You are a reminder assistant. Extract task + time. Convert to ISO. "
        "Use schedule_email tool with (task, when_iso)."
    ),
    tools=[schedule_email],
)

async def chat_loop():
    print("Reminder agent started. Type 'exit' to quit.")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in {"exit", "quit"}:
            break

        result = await Runner.run(reminder_agent, input=user_input)
        print("Agent:", result.final_output)

if __name__ == "__main__":
    asyncio.run(chat_loop())
