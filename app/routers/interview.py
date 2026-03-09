from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import InterviewStartRequest, InterviewResponseRequest, InterviewResponse
from app.agents.interview import InterviewAgent
from app.models import DBUser, DBSession, DBGoal

router = APIRouter()

@router.post("/start", response_model=dict)
def start_interview(request: InterviewStartRequest, db: Session = Depends(get_db)):
    """Start a new interview session"""
    # Check if user exists
    user = db.query(DBUser).filter(DBUser.user_id == request.user_id).first()
    if not user:
        user = DBUser(user_id=request.user_id, name=request.user_name)
        db.add(user)
        db.commit()
    
    # Create session
    interview_session = DBSession(user_id=user.id, session_type="interview", messages=[])
    db.add(interview_session)
    db.commit()
    
    # Start interview
    agent = InterviewAgent()
    greeting = agent.start_interview(request.user_name)
    
    # Save message
    interview_session.messages = [{"role": "assistant", "content": greeting}]
    db.commit()
    
    return {"message": greeting, "session_id": interview_session.id}

@router.post("/respond", response_model=InterviewResponse)
def respond_interview(request: InterviewResponseRequest, db: Session = Depends(get_db)):
    """Process user response in interview"""
    # Get user
    user = db.query(DBUser).filter(DBUser.user_id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get latest session
    session = db.query(DBSession).filter(
        DBSession.user_id == user.id,
        DBSession.session_type == "interview"
    ).order_by(DBSession.created_at.desc()).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="No active interview session")
    
    # Process response
    agent = InterviewAgent()
    
    # Reload conversation history
    if session.messages:
        for msg in session.messages:
            agent.add_to_history(msg['role'], msg['content'])
    
    result = agent.process_response(request.user_input)
    
    # Update session with ALL messages
    session.messages = [{"role": m.role, "content": m.content} for m in agent.conversation_history]
    db.commit()
    
    # If complete, create goal
    if result['complete'] and result['extracted_goal']:
        goal_data = result['extracted_goal']
        
        # Convert Goal object to dict for Pydantic
        extracted_goal_dict = {
            'title': goal_data.title,
            'description': goal_data.description,
            'why': goal_data.why,
            'obstacles': goal_data.obstacles,
            'milestones': goal_data.milestones,
            'priority': goal_data.priority
        }
        
        # Save to database
        db_goal = DBGoal(
            goal_id=goal_data.id,
            user_id=user.id,
            title=goal_data.title,
            description=goal_data.description,
            why=goal_data.why,
            obstacles=goal_data.obstacles,
            milestones=goal_data.milestones,
            priority=goal_data.priority
        )
        db.add(db_goal)
        db.commit()
        
        # Return with converted dict
        return InterviewResponse(
            response=result['response'],
            stage=result['stage'],
            complete=result['complete'],
            extracted_goal=extracted_goal_dict
        )
    
    return InterviewResponse(**result)