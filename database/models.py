from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    user_id: str
    name: str
    email: str
    password_hash: str
    created_at: str


@dataclass
class InterviewSession:
    session_id: str
    user_id: str
    candidate_name: str
    target_role: str
    interview_mode: str = "video"
