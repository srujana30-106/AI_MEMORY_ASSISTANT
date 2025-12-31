"""
Authentication router for signup, login, and email verification.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import secrets
import hashlib
import os
from jose import JWTError, jwt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

from app.database import get_db
from app.models.user import User, VerificationToken
from app.schemas.auth import SignupRequest, LoginRequest, VerifyRequest

# -------------------------------------------------
# Environment setup
# -------------------------------------------------
load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-in-production")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

router = APIRouter(prefix="/api/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# -------------------------------------------------
# Utility functions
# -------------------------------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# -------------------------------------------------
# Email Service
# -------------------------------------------------
class EmailService:
    def __init__(self, user: str, password: str):
        self.user = user
        self.password = password
        self.enabled = bool(user and password)

    def send_verification_email(self, to_email: str, link: str) -> bool:
        if not self.enabled:
            print(f"[DEV MODE] Verification link: {link}")
            return False

        try:
            msg = MIMEMultipart()
            msg["From"] = self.user
            msg["To"] = to_email
            msg["Subject"] = "Verify your email"

            body = f"""
            <p>Click the link below to verify your email and set your password:</p>
            <a href="{link}">{link}</a>
            """
            msg.attach(MIMEText(body, "html"))

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(self.user, self.password)
            server.sendmail(self.user, to_email, msg.as_string())
            server.quit()
            return True
        except Exception as e:
            print("Failed to send email:", e)
            return False


email_service = EmailService(EMAIL_USER, EMAIL_PASS)

# -------------------------------------------------
# Routes
# -------------------------------------------------

@router.post("/signup")
async def signup(request: SignupRequest, db: Session = Depends(get_db)):
    email = request.email.lower()
    user = db.query(User).filter(User.email == email).first()

    # ❌ already verified → block
    if user and user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email already registered. Please login."
        )

    # generate token
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=24)

    # 🔁 resend verification
    if user and not user.is_verified:
        user.verification_token = token

        # invalidate old tokens
        db.query(VerificationToken).filter(
            VerificationToken.email == email,
            VerificationToken.used == False
        ).update({"used": True})

        db.add(VerificationToken(
            email=email,
            token=token,
            expires_at=expires_at
        ))
        db.commit()

    # 🆕 new user
    if not user:
        user = User(
            email=email,
            is_verified=False,
            verification_token=token
        )
        db.add(user)
        db.add(VerificationToken(
            email=email,
            token=token,
            expires_at=expires_at
        ))
        db.commit()

    verification_url = f"{FRONTEND_URL}/verify?token={token}&email={email}"
    sent = email_service.send_verification_email(email, verification_url)

    response = {"message": "Verification link sent to your email."}

    if not sent:
        response["verification_url"] = verification_url
        response["note"] = "Email failed. Use this link for testing."

    return response


@router.post("/verify")
async def verify_email(request: VerifyRequest, db: Session = Depends(get_db)):
    email = request.email.lower()
    token = request.token

    verification = db.query(VerificationToken).filter(
        VerificationToken.email == email,
        VerificationToken.token == token,
        VerificationToken.used == False
    ).first()

    if not verification or verification.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.hashed_password = hash_password(request.password)
    user.is_verified = True
    user.verification_token = None
    verification.used = True

    db.commit()

    access_token = create_access_token({"sub": user.email})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Account verified successfully"
    }


@router.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    email = request.email.lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_verified:
        raise HTTPException(status_code=401, detail="Email not verified")

    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me")
async def me(current_user: User = Depends(get_current_user)):
    return current_user.to_dict()
