from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    Boolean,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base


class DBUser(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)  # e.g., "demo_user_001"
    name = Column(String, nullable=False)
    coaching_style = Column(String, default="supportive")
    work_style = Column(String, default="focused")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    goals = relationship("DBGoal", back_populates="user")
    sessions = relationship("DBSession", back_populates="user")


class DBGoal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    goal_id = Column(String, unique=True, index=True)  # e.g., "goal_20240101_120000"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    why = Column(Text)
    obstacles = Column(JSON)  # List[str] as JSON
    milestones = Column(JSON)  # List[str] as JSON
    priority = Column(String, default="medium")
    status = Column(String, default="active")
    target_date = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("DBUser", back_populates="goals")


class DBSession(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_type = Column(String, nullable=False)  # "interview", "reflection", "mission_review"
    messages = Column(JSON, default=list)  # List[Dict] for conversation history
    reflection_data = Column(JSON, default=dict)  # For reflections: {"story": "", "wins": [], "blockers": [], "energy_level": 5, "insights": []}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("DBUser", back_populates="sessions")


class DBMission(Base):
    __tablename__ = "missions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(String, nullable=False)  # "YYYY-MM-DD"
    mission_statement = Column(Text, nullable=False)
    tasks = Column(JSON, default=list)  # List[Dict]
    focus_goal_id = Column(String)  # References goal_id
    context_used = Column(JSON, default=list)  # List[str]
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DBReflection(Base):
    __tablename__ = "reflections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(String, nullable=False)  # "YYYY-MM-DD"
    story = Column(Text)
    wins = Column(JSON, default=list)  # List[str]
    blockers = Column(JSON, default=list)  # List[str]
    energy_level = Column(Integer)
    insights = Column(JSON, default=list)  # List[str]
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("DBUser")