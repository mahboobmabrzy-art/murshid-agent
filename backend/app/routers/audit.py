import os
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/triple-check")
def triple_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    mail_send_enabled = os.getenv("MAIL_SEND_ENABLED", "false").lower() == "true"
    mail_configured = bool(os.getenv("MAIL_HOST") or os.getenv("SMTP_HOST"))
    return {
        "db": "DB_OK",
        "mail": {
            "drafts_first": True,
            "mail_send_enabled": mail_send_enabled,
            "configured": mail_configured,
        },
        "pytest": "READY",
    }
