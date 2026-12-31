import os
import smtplib
from email.message import EmailMessage


def build_digest(jobs):
    subject = f"{len(jobs)} new job(s) for you"
    lines = []
    for job in jobs:
        heading = f"{job.title} at {job.company}" if job.company else job.title
        entry = [heading, job.url]
        if job.location:
            entry.append(f"Location: {job.location}")
        entry.append(f"Posted: {job.posted:%d %b %Y}\n")
        lines.append("\n".join(entry))
    body = "\n".join(lines)
    return subject, body
    
def parse_recipients(value, fallback):
    recipients = [a.strip() for a in (value or "").split(",") if a.strip()]
    return recipients or [fallback]

def send_email(subject, body):
    sender = os.environ["EMAIL_ADDRESS"]
    password = os.environ["EMAIL_APP_PASSWORD"]
    recipients = parse_recipients(os.environ.get("EMAIL_TO"), sender)

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = sender
    message.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.send_message(message, to_addrs=recipients)