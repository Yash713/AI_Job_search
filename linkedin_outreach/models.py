"""Data models for tracked LinkedIn contacts and their generated drafts."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel


class ContactStatus(str, Enum):
    DRAFTING = "drafting"
    READY_TO_SEND = "ready_to_send"
    SENT = "sent"
    REPLIED = "replied"
    REFERRED = "referred"


class DraftType(str, Enum):
    CONNECTION_NOTE = "connection_note"
    REFERRAL_ASK = "referral_ask"


class TargetContact(BaseModel):
    id: Optional[int] = None
    job_id: str
    full_name: str
    linkedin_profile_url: str
    company: Optional[str] = None
    title: Optional[str] = None
    mutual_connections_notes: Optional[str] = None
    status: ContactStatus = ContactStatus.DRAFTING
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class OutreachDraft(BaseModel):
    id: Optional[int] = None
    contact_id: int
    draft_type: DraftType
    generated_text: str
    character_count: int
    created_at: Optional[str] = None
