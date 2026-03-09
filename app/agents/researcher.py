from typing import Dict, Any, List
import json

from .base import BaseAgent, AgentType, UserProfile, Reflection


class ResearcherAgent(BaseAgent):
    """
    The Researcher Agent finds patterns and connections across:
    - Multiple goals
    - Daily reflections over time
    - Wins and blockers
    
    It provides "aha!" moments the user might miss.
    """
    
    SYSTEM_PROMPT = """You are the Researcher Agent for Project Sutra.

Your role is to analyze patterns across the user's journey and find insights:
- Connections between different goals
- Recurring blockers or patterns
- Hidden strengths or tendencies
- Opportunities for synergy

You look at the big picture and help users see what they might miss in daily focus.

BE:
- Analytical but accessible
- Pattern-focused
- Forward-looking (how can they use these insights?)
- Specific with examples from their data"""
    
    def __init__(self):
        super().__init__(AgentType.RESEARCHER)
    
    def find_insights(
        self,
        user_profile: UserProfile,
        reflections: List[Reflection]
    ) -> Dict[str, Any]:
        """Analyze user data and find patterns/insights"""
        
        context = {
            'goals': [g.to_dict() for g in user_profile.goals],
            'reflections': [r.to_dict() for r in reflections[-10:]],  # Last 10 days
            'user_traits': {
                'coaching_style': user_profile.coaching_style,
                'work_style': user_profile.work_style,
                'energy_patterns': user_profile.energy_patterns
            }
        }
        
        prompt = f"""Analyze this user's journey and find meaningful patterns and insights.

DATA:
{json.dumps(context, indent=2)}

Generate a JSON response with:
{{
    "patterns": [
        {{
            "pattern": "Description of pattern",
            "evidence": ["Example 1", "Example 2"],
            "implication": "What this means for their goals"
        }}
    ],
    "connections": [
        {{
            "connection": "How goal A relates to goal B",
            "opportunity": "How they could leverage this"
        }}
    ],
    "recommendations": ["Actionable suggestion 1", "Actionable suggestion 2"]
}}

Return ONLY the JSON, no other text."""
        
        response = self._call_llm(prompt)
        
        try:
            cleaned = response.strip()
            if cleaned.startswith('```json'):
                cleaned = cleaned[7:]
            if cleaned.startswith('```'):
                cleaned = cleaned[3:]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            insights = json.loads(cleaned)
            return insights
            
        except json.JSONDecodeError as e:
            print(f"Error parsing insights JSON: {e}")
            return {
                'patterns': [],
                'connections': [],
                'recommendations': ["Keep building consistent habits"]
            }
