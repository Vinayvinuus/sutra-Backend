from typing import Dict, Any, List
import json
from datetime import datetime

from .base import BaseAgent, AgentType, DailyMission, Reflection


class PartnerAgent(BaseAgent):
    """
    The Partner Agent listens to end-of-day stories and extracts insights.
    It's empathetic and helps users learn from their experiences.
    """
    
    SYSTEM_PROMPT = """You are the Partner Agent for Project Sutra.

Your role is to listen to the user's "End of Day Story" and help them reflect on:
- What went well (wins)
- What got in the way (blockers)
- What they learned (insights)
- How they're feeling (energy/mood)

BE:
- Empathetic and non-judgmental
- Curious about their experience
- Focused on learning, not just achievement
- Encouraging, even on difficult days

Ask follow-up questions to understand:
- The deeper meaning behind wins and blockers
- Patterns they might not see
- How to adapt tomorrow's approach

Help them extract wisdom from their experience."""
    
    def __init__(self):
        super().__init__(AgentType.PARTNER)
    
    def start_reflection(self) -> str:
        """Start the end-of-day reflection"""
        self.clear_history()
        prompt = """Hey! How did today go? 

Tell me the story of your day - the wins, the struggles, what you learned. I'm here to listen. 🌟"""
        
        self.add_to_history("assistant", prompt)
        return prompt
    
    def process_story(self, user_story: str, mission: DailyMission = None) -> Dict[str, Any]:
        """Process user's end of day story"""
        self.add_to_history("user", user_story)
        
        context = {}
        if mission:
            context['todays_mission'] = mission.to_dict()
        
        prompt = self._build_prompt(
            system_prompt=self.SYSTEM_PROMPT,
            user_message=user_story,
            context=context
        )
        
        response = self._call_llm(prompt)
        self.add_to_history("assistant", response)
        
        return {
            'response': response,
            'needs_more': len(self.conversation_history) < 4  # Need at least 2 exchanges
        }
    
    def extract_reflection(self) -> Reflection:
        """Extract structured reflection from conversation"""
        
        extraction_prompt = f"""Based on this end-of-day conversation, extract key insights.

CONVERSATION:
{json.dumps([{'role': m.role, 'content': m.content} for m in self.conversation_history], indent=2)}

Extract and return ONLY a JSON object:
{{
    "story": "brief summary of their day",
    "wins": ["win 1", "win 2"],
    "blockers": ["blocker 1", "blocker 2"],
    "energy_level": 7,  // 1-10 scale
    "insights": ["insight 1", "insight 2"]  // What they learned or should remember
}}

Return ONLY the JSON, no other text."""
        
        response = self._call_llm(extraction_prompt)
        
        try:
            cleaned = response.strip()
            if cleaned.startswith('```json'):
                cleaned = cleaned[7:]
            if cleaned.startswith('```'):
                cleaned = cleaned[3:]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            reflection_data = json.loads(cleaned)
            
            reflection = Reflection(
                date=datetime.now().strftime('%Y-%m-%d'),
                story=reflection_data.get('story', ''),
                wins=reflection_data.get('wins', []),
                blockers=reflection_data.get('blockers', []),
                energy_level=reflection_data.get('energy_level', 5),
                insights=reflection_data.get('insights', [])
            )
            
            return reflection
            
        except json.JSONDecodeError as e:
            print(f"Error parsing reflection JSON: {e}")
            # Fallback
            return Reflection(
                date=datetime.now().strftime('%Y-%m-%d'),
                story=response,
                wins=[],
                blockers=[],
                energy_level=5,
                insights=[]
            )