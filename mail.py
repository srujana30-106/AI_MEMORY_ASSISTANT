from dotenv import load_dotenv
import os, smtplib

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

print("USER:", EMAIL_USER)
print("PASS:", EMAIL_PASS)

server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()
server.login(EMAIL_USER, EMAIL_PASS)

server.sendmail(
    EMAIL_USER,
    EMAIL_USER,
    "Subject: SMTP Test\n\nSMTP WORKS"
)

server.quit()
print("SUCCESS")
