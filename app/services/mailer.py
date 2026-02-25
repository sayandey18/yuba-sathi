from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from app.core.config import settings

conf = None
# if settings.SMTP_HOST and settings.SMTP_PORT:
#     conf = ConnectionConfig(
#         MAIL_USERNAME=settings.SMTP_USERNAME,
#         MAIL_PASSWORD=settings.SMTP_PASSWORD,
#         MAIL_FROM=settings.SMTP_FROM,
#         MAIL_PORT=settings.SMTP_PORT,
#         MAIL_SERVER=settings.SMTP_HOST,
#         MAIL_STARTTLS=True,
#         MAIL_SSL_TLS=False
#     )

async def send_verification_email(email_to: str, token: str):
    link = f"/auth/verify-email?token={token}"
    subject = "Verify your Banglar Yuva Sathi account"
    body = f"Click to verify your email (expires in {settings.EMAIL_VERIFICATION_EXPIRE} minutes): {link}"
    if conf:
        message = MessageSchema(
            subject=subject,
            recipients=[email_to],
            body=body,
            subtype="plain"
        )
        fm = FastMail(conf)
        await fm.send_message(message)
    else:
        # Fallback for development
        print(f"[MAIL MOCK] To: {email_to}\nSubject: {subject}\n\n{body}")