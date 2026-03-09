from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import MissionGenerateRequest, MissionResponse
from app.agents.coach import CoachAgent
from app.models import DBUser, DBGoal, DBMission
from datetime import datetime

router = APIRouter()

@router.post("/generate", response_model=MissionResponse)
def generate_mission(request: MissionGenerateRequest, db: Session = Depends(get_db)):
    """Generate daily mission for user"""
    user = db.query(DBUser).filter(DBUser.user_id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    goals = db.query(DBGoal).filter(DBGoal.user_id == user.id).all()
    if not goals:
        raise HTTPException(status_code=400, detail="No goals found. Complete interview first.")
    
    # Build UserProfile (simplified)
    from app.agents.coach import UserProfile, Goal
    goal_instances = [Goal(
        id=g.goal_id,
        title=g.title,
        description=g.description,
        why=g.why,
        obstacles=g.obstacles,
        milestones=g.milestones,
        priority=g.priority
    ) for g in goals]
    
    user_profile = UserProfile(
        user_id=user.user_id,
        name=user.name,
        goals=goal_instances,
        personality_traits={},
        energy_patterns={'preferred_time': 'morning'},
        coaching_style=user.coaching_style,
        work_style=user.work_style,
        constraints=[]
    )
    
    # Generate mission
    agent = CoachAgent()
    reflections = db.query(DBReflection).filter(DBReflection.user_id == user.id).all()
    mission = agent.create_daily_mission(user_profile, reflections)

    
    # Save to DB
    db_mission = DBMission(
        user_id=user.id,
        date=mission.date,
        mission_statement=mission.mission_statement,
        tasks=mission.tasks,
        focus_goal_id=mission.focus_goal
    )
    db.add(db_mission)
    db.commit()
    
    return MissionResponse(**mission.__dict__)

@router.get("/list/{user_id}")
def list_missions(user_id: str, db: Session = Depends(get_db)):
    """Get all missions for user"""
    user = db.query(DBUser).filter(DBUser.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    missions = db.query(DBMission).filter(DBMission.user_id == user.id).all()
    return [{"id": m.id, "date": m.date, "mission": m.mission_statement, "tasks": m.tasks} for m in missions]