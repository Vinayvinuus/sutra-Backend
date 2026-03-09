from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import DBUser, DBGoal, DBMission, DBReflection
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/stats")
def get_admin_stats(db: Session = Depends(get_db)):
    """Get comprehensive admin statistics"""
    
    # Total counts
    total_users = db.query(DBUser).count()
    total_goals = db.query(DBGoal).count()
    total_missions = db.query(DBMission).count()
    total_reflections = db.query(DBReflection).count()
    
    # Recent users with goal counts
    recent_users = (
        db.query(
            DBUser.name,
            DBUser.user_id,
            DBUser.created_at,
            func.count(DBGoal.id).label('goals_count')
        )
        .outerjoin(DBGoal, DBUser.id == DBGoal.user_id)
        .group_by(DBUser.id)
        .order_by(DBUser.created_at.desc())
        .limit(10)
        .all()
    )
    
    # Daily activity for the last 7 days
    seven_days_ago = datetime.now() - timedelta(days=7)
    daily_users = []
    
    for i in range(7):
        date = seven_days_ago + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')
        
        count = db.query(DBUser).filter(
            func.date(DBUser.created_at) <= date_str
        ).count()
        
        daily_users.append({
            'date': date.strftime('%b %d'),
            'users': count
        })
    
    return {
        'total_users': total_users,
        'total_goals': total_goals,
        'total_missions': total_missions,
        'total_reflections': total_reflections,
        'recent_users': [
            {
                'name': user.name,
                'user_id': user.user_id,
                'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else 'N/A',
                'goals_count': user.goals_count
            }
            for user in recent_users
        ],
        'daily_activity': daily_users
    }