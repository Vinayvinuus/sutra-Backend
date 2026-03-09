import os
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from typing import Optional

# FORCE LOAD .env file from project root
env_path = Path(__file__).parent.parent.parent / '.env'
print(f"🔍 Looking for .env at: {env_path}")
print(f"📁 .env exists: {env_path.exists()}")

load_dotenv(dotenv_path=env_path, override=True)

class LLMClient:
    def __init__(self):
        # Try multiple ways to get the API key
        self.api_key = os.getenv("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
        
        print(f"🔑 API Key found: {bool(self.api_key)}")
        if self.api_key:
            print(f"🔑 API Key length: {len(self.api_key)}")
            print(f"🔑 API Key starts with: {self.api_key[:10]}...")
        
        if not self.api_key:
            print("❌ ERROR: GEMINI_API_KEY not found!")
            print(f"   Current working directory: {os.getcwd()}")
            print(f"   Looking for .env at: {env_path}")
            print(f"   .env exists: {env_path.exists()}")
            print("\n📋 Environment variables containing 'GEMINI':")
            for key in os.environ:
                if 'GEMINI' in key.upper():
                    print(f"   - {key}")
            self.available = False
            self.model = None
        else:
            try:
                genai.configure(api_key=self.api_key)
                # Use gemini-2.5-pro (most reliable)
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.available = True
                print("✅ Gemini API initialized successfully!")
            except Exception as e:
                print(f"❌ Error initializing Gemini: {e}")
                print(f"   This might mean your API key is invalid or incomplete")
                self.available = False
                self.model = None
    
    def generate_response(self, prompt: str) -> str:
        """Generate dynamic response using Gemini API"""
        if not self.available or not self.model:
            print("⚠️  Using fallback - Gemini not available")
            return self._fallback_response(prompt)
        
        try:
            # Configure generation settings for better responses
            generation_config = {
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 1024,
            }
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            if response and response.text:
                print(f"✅ Generated {len(response.text)} chars from Gemini")
                return response.text
            else:
                print("⚠️  Empty response from Gemini, using fallback")
                return self._fallback_response(prompt)
                
        except Exception as e:
            print(f"❌ LLM API error: {e}")
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt: str) -> str:
        """Enhanced rule-based fallback when API is unavailable"""
        prompt_lower = prompt.lower()
        
        # Interview responses
        if "interview" in prompt_lower or "goal" in prompt_lower:
            if any(word in prompt_lower for word in ["learn", "nodejs", "python", "coding"]):
                return """That's exciting! Learning new technologies is always rewarding. 

Let me understand better:
1. What's motivating you to learn this right now?
2. Do you have a specific project or goal in mind?
3. What's your current experience level with similar technologies?"""
            
            elif any(word in prompt_lower for word in ["build", "create", "make"]):
                return """Building something new - I love it! 

To help you succeed, I'd like to know:
- What inspired this project idea?
- Who is it for (yourself, others, a business)?
- What's your timeline looking like?"""
            
            else:
                return """That's a great goal! To help you achieve it, I need to understand it better.

Can you tell me:
- Why is this important to you right now?
- What would success look like?
- What resources or time do you have available?"""
        
        # Reflection responses
        elif "reflection" in prompt_lower or "story" in prompt_lower:
            return """Thanks for sharing your day with me. 

I'd love to hear more:
- What felt most meaningful or productive today?
- Were there any unexpected challenges?
- How are you feeling energy-wise?"""
        
        # Default
        else:
            return """I'd love to learn more about that. Could you tell me more details so I can help you better?"""