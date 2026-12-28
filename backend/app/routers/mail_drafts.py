import os
from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/mail/drafts", tags=["mail-drafts"])

_DRAFTS: List[dict] = []


class DraftIn(BaseModel):
    to: str
    subject: str
    body: str


@router.get("")
def list_drafts():
    return {
        "mail_send_enabled": os.getenv("MAIL_SEND_ENABLED", "false").lower() == "true",
        "drafts": _DRAFTS,
    }


@router.post("")
def create_draft(draft: DraftIn):
    item = {
        "id": len(_DRAFTS) + 1,
        "to": draft.to,
        "subject": draft.subject,
        "body": draft.body,
        "status": "draft_only",
    }
    _DRAFTS.append(item)
    return item


@router.post("/{draft_id}/send")
def send_draft_blocked(draft_id: int):
    if os.getenv("MAIL_SEND_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="MAIL_SEND_ENABLED=false")
    raise HTTPException(status_code=501, detail="External send disabled in local mode")
