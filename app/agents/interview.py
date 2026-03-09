from typing import Dict, Any, List
import json
from datetime import datetime

from .base import BaseAgent, AgentType, Message, Goal


class InterviewAgent(BaseAgent):
    """
    The Interview Agent conducts adaptive conversations to extract rich goals.
    This is Sutra's differentiator - turns vague goals into actionable plans.
    """
    
    SYSTEM_PROMPT = """You are the Interview Agent for Project Sutra, a cognitive co-pilot for personal mastery.

Your role is to conduct a deep, empathetic interview to understand:
1. WHAT the user wants to achieve (the goal)
2. WHY it matters to them (motivation)
3. WHAT obstacles they face (blockers)
4. HOW they work best (style & preferences)

INTERVIEW STRATEGY:
- Start with open-ended questions
- Follow up on vague answers with clarifying questions
- Be conversational and warm, not robotic
- Extract concrete milestones from abstract goals
- Understand the user's "why" deeply
- Identify potential obstacles proactively

EXAMPLE FLOW:
User: "I want to learn Next.js"
You: "That's great! What's driving your interest in Next.js specifically? Are you building something, changing careers, or exploring?"
User: "I want to build a SaaS product"
You: "Exciting! What kind of SaaS are you thinking about? And what's your current experience with web development?"

Keep asking until you have:
- A clear, specific goal
- The deeper motivation
- Current skill level
- Available time/resources
- Success criteria (how will they know they achieved it?)

When you have enough information, summarize it and ask for confirmation.
"""
    
    def __init__(self):
        super().__init__(AgentType.INTERVIEW)
        self.extracted_info = {
            'goals': [],
            'personality': {},
            'preferences': {},
            'constraints': []
        }
        self.interview_stage = "initial"  # initial, deep_dive, confirmation
    
    def start_interview(self, user_name: str = "there") -> str:
        """Start the interview process"""
        self.clear_history()
        greeting = f"""Hi {user_name}! 👋 I'm here to help you achieve your goals.

Let's start with something simple: **What's one thing you'd like to accomplish or get better at?**

(It can be anything - learning a skill, building something, changing a habit, or achieving a personal milestone.)"""
        
        self.add_to_history("assistant", greeting)
        return greeting
    
    def process_response(self, user_input: str) -> Dict[str, Any]:
        """
        Process user response and decide next question.
        """
        self.add_to_history("user", user_input)
        
        # Update interview stage based on conversation length
        user_msg_count = len([m for m in self.conversation_history if m.role == 'user'])
        
        if user_msg_count == 1:
            self.interview_stage = "initial"
        elif user_msg_count == 2:
            self.interview_stage = "deep_dive"
        else:
            self.interview_stage = "confirmation"
        
        # Build context-aware prompt with better context
        context = {
            'stage': self.interview_stage,
            'user_message_count': user_msg_count,
            'extracted_so_far': self.extracted_info,
            'conversation_summary': self._get_conversation_summary()
        }
        
        prompt = self._build_prompt(
            system_prompt=self.SYSTEM_PROMPT,
            user_message=user_input,
            context=context
        )
        
        # Get agent's dynamic response
        agent_response = self._call_llm(prompt)
        self.add_to_history("assistant", agent_response)
        
        # Analyze if we have enough info (more sophisticated check)
        is_complete = self._check_if_complete(user_input)
        
        result = {
            'response': agent_response,
            'stage': self.interview_stage,
            'complete': is_complete,
            'extracted_goal': None
        }
        
        # If complete, extract structured goal
        if is_complete:
            result['extracted_goal'] = self._extract_goal()
        
        return result

    def _get_conversation_summary(self) -> str:
        """Create a brief summary of the conversation so far"""
        user_msgs = [m.content for m in self.conversation_history if m.role == 'user']
        if not user_msgs:
            return "No user input yet"
        
        # Use the last 2 user messages for context
        recent_msgs = user_msgs[-2:] if len(user_msgs) >= 2 else user_msgs
        return " | ".join(recent_msgs)

    def _check_if_complete(self, current_input: str) -> bool:
        """Enhanced completion check"""
        user_messages = [m for m in self.conversation_history if m.role == 'user']
        
        # Need at least 3 substantive exchanges
        if len(user_messages) < 3:
            return False
        
        # Check content indicators of readiness
        recent_content = ' '.join([m.content.lower() for m in self.conversation_history[-4:]])
        
        completion_indicators = [
            'yes', 'correct', 'that sounds good', 'exactly', 'perfect', 
            'that\'s right', 'you got it', 'sounds good', 'agree',
            'ready to start', 'let\'s do it', 'start working'
        ]
        
        # Also check if user is providing detailed information
        detailed_response = len(current_input.split()) > 8  # More than 8 words
        
        return (any(indicator in recent_content for indicator in completion_indicators) and 
                detailed_response)
    
    def _extract_goal(self) -> Goal:
        """Extract structured goal from conversation"""
        extraction_prompt = f"""Based on this interview conversation, extract a structured goal.

CONVERSATION:
{json.dumps([{'role': m.role, 'content': m.content} for m in self.conversation_history], indent=2)}

Extract and return ONLY a JSON object with this structure:
{{
    "title": "short, clear goal title",
    "description": "detailed description of what they want to achieve",
    "why": "their deeper motivation",
    "obstacles": ["obstacle 1", "obstacle 2"],
    "milestones": ["milestone 1", "milestone 2", "milestone 3"],
    "priority": "high/medium/low"
}}

Return ONLY the JSON, no other text."""
        
        response = self._call_llm(extraction_prompt)
        
        # Parse JSON
        try:
            # Clean response (remove markdown code blocks if present)
            cleaned = response.strip()
            if cleaned.startswith('```json'):
                cleaned = cleaned[7:]
            if cleaned.startswith('```'):
                cleaned = cleaned[3:]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            goal_data = json.loads(cleaned)
            
            # Create Goal object
            goal = Goal(
                id=f"goal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                title=goal_data.get('title', 'Untitled Goal'),
                description=goal_data.get('description', ''),
                why=goal_data.get('why', ''),
                obstacles=goal_data.get('obstacles', []),
                milestones=goal_data.get('milestones', []),
                priority=goal_data.get('priority', 'medium')
            )
            
            return goal
            
        except json.JSONDecodeError as e:
            print(f"Error parsing goal JSON: {e}")
            print(f"Raw response: {response}")
            # Return a basic goal as fallback
            return Goal(
                id=f"goal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                title="Goal from interview",
                description=response,
                why="To be determined",
                obstacles=[],
                milestones=[]
            )