from typing import List, Optional, Dict
from pydantic import BaseModel


class InterviewStartRequest(BaseModel):
    user_id: str
    user_name: str


class InterviewResponseRequest(BaseModel):
    user_id: str
    user_input: str


class ExtractedGoal(BaseModel):
    title: str
    description: Optional[str] = None
    why: Optional[str] = None
    obstacles: Optional[List[str]] = None
    milestones: Optional[List[str]] = None
    priority: Optional[str] = "medium"


class InterviewResponse(BaseModel):
    response: str
    stage: str
    complete: bool
    extracted_goal: Optional[ExtractedGoal] = None


class MissionGenerateRequest(BaseModel):
    user_id: str


class MissionResponse(BaseModel):
    date: str
    mission_statement: str
    tasks: List[Dict[str, str]]
    focus_goal: str
    context_used: Optional[List[str]] = None

class ReflectionStartRequest(BaseModel):
    user_id: str

class ReflectionStoryRequest(BaseModel):
    user_id: str
    user_story: str
    date: str

class ReflectionResponse(BaseModel):
    response: str
    needs_more: bool
