from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from app.agents.llm_client import LLMClient

class AgentType(Enum):
    INTERVIEW = "interview"
    COACH = "coach"
    PARTNER = "partner"
    RESEARCHER = "researcher"


@dataclass
class Message:
    role: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Goal:
    id: str
    title: str
    description: Optional[str] = None
    why: Optional[str] = None
    obstacles: Optional[List[str]] = None
    milestones: Optional[List[str]] = None
    priority: str = "medium"


@dataclass
class DailyMission:
    date: str
    mission_statement: str
    tasks: List[Dict[str, Any]]
    focus_goal: str
    context_used: List[str]


@dataclass
class Reflection:
    date: str
    story: str
    wins: List[str]
    blockers: List[str]
    energy_level: int
    insights: List[str]


@dataclass
class UserProfile:
    user_id: str
    name: str
    goals: List[Goal]
    personality_traits: Dict[str, Any]
    energy_patterns: Dict[str, Any]
    coaching_style: str
    work_style: str
    constraints: List[str]



class BaseAgent:
    """Minimal BaseAgent for local development and tests."""

    def __init__(self, agent_type: AgentType, model_name: Optional[str] = None):
        self.agent_type = agent_type
        self.model_name = model_name or "gemini-pro"
        self.conversation_history: List[Message] = []
        self.llm = LLMClient()   # <--- IMPORTANT: CONNECT GEMINI

    def add_to_history(self, role: str, content: str) -> None:
        self.conversation_history.append(Message(role=role, content=content))

    def clear_history(self) -> None:
        self.conversation_history = []

    def _build_prompt(self, system_prompt: str, user_message: str, context: Optional[Dict[str, Any]] = None) -> str:
        parts: List[str] = [system_prompt.strip(), "\n\n"]
        if context:
            try:
                import json
                parts.append("CONTEXT:\n" + json.dumps(context, indent=2) + "\n\n")
            except:
                parts.append("CONTEXT:\n" + str(context) + "\n\n")

        if self.conversation_history:
            parts.append("CONVERSATION HISTORY:\n")
            for m in self.conversation_history[-6:]:
                parts.append(f"{m.role.upper()}: {m.content}\n")
            parts.append("\n")

        parts.append(f"USER: {user_message}\n\nASSISTANT:")
        return "".join(parts)


    def _call_llm(self, prompt: str) -> str:
        """Unified LLM caller for all agents."""
        return self.llm.generate_response(prompt)
