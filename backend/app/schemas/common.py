"""Esquemas Pydantic compartidos entre dominios."""

from typing import Optional

from pydantic import BaseModel


class HumanApprovalRequest(BaseModel):
    action_id: str
    approved: bool
    feedback: Optional[str] = None