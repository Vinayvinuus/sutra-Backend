from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    ReflectionStartRequest,
    ReflectionStoryRequest,
    ReflectionResponse
)
from app.models import DBUser, DBReflection, DBSession, DBMission
from app.agents.partner import PartnerAgent
from app.agents.base import DailyMission
from datetime import datetime

router = APIRouter()

# Store active reflection sessions
active_reflections = {}


@router.post("/start", response_model=dict)
def start_reflection(request: ReflectionStartRequest, db: Session = Depends(get_db)):
    """Start end-of-day reflection"""
    
    user = db.query(DBUser).filter(DBUser.user_id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create partner agent
    agent = PartnerAgent()
    greeting = agent.start_reflection()
    
    # Store in active sessions
    active_reflections[request.user_id] = agent
    
    # Save session
    db_session = DBSession(
        user_id=user.id,
        session_type="reflection",
        messages=[{"role": "assistant", "content": greeting, "timestamp": datetime.now().isoformat()}]
    )
    db.add(db_session)
    db.commit()
    
    return {
        "message": "Reflection started",
        "greeting": greeting
    }


@router.post("/story", response_model=ReflectionResponse)
def process_story(request: ReflectionStoryRequest, db: Session = Depends(get_db)):
    """Process user's end-of-day story"""
    
    user = db.query(DBUser).filter(DBUser.user_id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get or create agent
    agent = active_reflections.get(request.user_id)
    if not agent:
        agent = PartnerAgent()
        
        # Try to restore from latest reflection session
        latest_session = (
            db.query(DBSession)
            .filter(DBSession.user_id == user.id, DBSession.session_type == "reflection")
            .order_by(DBSession.created_at.desc())
            .first()
        )
        
        if latest_session and latest_session.messages:
            for msg in latest_session.messages:
                agent.add_to_history(msg["role"], msg["content"])
        
        active_reflections[request.user_id] = agent
    
    # Get today's mission if exists
    mission = None
    db_mission = (
        db.query(DBMission)
        .filter(DBMission.user_id == user.id, DBMission.date == request.date)
        .first()
    )
    
    if db_mission:
        mission = DailyMission(
            date=db_mission.date,
            mission_statement=db_mission.mission_statement,
            tasks=db_mission.tasks,
            focus_goal=db_mission.focus_goal_id or "",
            context_used=db_mission.context_used or []
        )
    
    # Process story
    result = agent.process_story(request.user_story, mission)
    
    # Update session
    latest_session = (
        db.query(DBSession)
        .filter(DBSession.user_id == user.id, DBSession.session_type == "reflection")
        .order_by(DBSession.created_at.desc())
        .first()
    )
    
    if latest_session:
        latest_session.messages = [
            {"role": m.role, "content": m.content, "timestamp": m.timestamp}
            for m in agent.conversation_history
        ]
        db.commit()
    
    # If reflection is complete, extract and save
    if not result['needs_more']:
        reflection = agent.extract_reflection()
        
        # Check if reflection already exists for this date
        existing = (
            db.query(DBReflection)
            .filter(DBReflection.user_id == user.id, DBReflection.date == request.date)
            .first()
        )
        
        if existing:
            # Update
            existing.story = reflection.story
            existing.wins = reflection.wins
            existing.blockers = reflection.blockers
            existing.energy_level = reflection.energy_level
            existing.insights = reflection.insights
        else:
            # Create new
            db_reflection = DBReflection(
                user_id=user.id,
                date=request.date,
                story=reflection.story,
                wins=reflection.wins,
                blockers=reflection.blockers,
                energy_level=reflection.energy_level,
                insights=reflection.insights
            )
            db.add(db_reflection)
        
        db.commit()
        
        # Clean up active session
        if request.user_id in active_reflections:
            del active_reflections[request.user_id]
    
    return ReflectionResponse(
        response=result['response'],
        needs_more=result['needs_more']
    )


@router.get("/history/{user_id}")
def get_reflection_history(user_id: str, limit: int = 7, db: Session = Depends(get_db)):
    """Get user's reflection history"""
    
    user = db.query(DBUser).filter(DBUser.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    reflections = (
        db.query(DBReflection)
        .filter(DBReflection.user_id == user.id)
        .order_by(DBReflection.created_at.desc())
        .limit(limit)
        .all()
    )
    
    return [
        {
            "date": r.date,
            "story": r.story,
            "wins": r.wins,
            "blockers": r.blockers,
            "energy_level": r.energy_level,
            "insights": r.insights
        }
        for r in reflections
    ]