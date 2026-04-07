from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from openenv_core import Action as BaseAction, Observation as BaseObservation, State as BaseState

class TicketStatus(str, Enum):
    OPEN = "open"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ActionType(str, Enum):
    CATEGORIZE = "categorize"
    RESPOND = "respond"
    ESCALATE = "escalate"
    CLOSE = "close"

class Observation(BaseObservation):
    ticket_id: str
    subject: str
    body: str
    history: List[str] = []
    current_status: TicketStatus = TicketStatus.OPEN
    current_category: Optional[str] = None
    current_priority: Optional[Priority] = None
    last_action_error: Optional[str] = None

class EnvState(BaseState):
    task_id: str
    ticket_id: str
    done: bool = False
    metadata: Dict[str, Any] = {}

class Action(BaseAction):
    action_type: ActionType = Field(...)
    category: Optional[str] = None
    priority: Optional[Priority] = None
    response_text: Optional[str] = None
    escalation_reason: Optional[str] = None

class Reward(BaseModel):
    value: float = Field(default=0.0, ge=0.0, le=1.0)
    details: Dict[str, float] = {}
