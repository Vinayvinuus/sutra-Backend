"""
Test script to verify dynamic agent responses
Run this after setting up your Gemini API key
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.agents.llm_client import LLMClient
from app.agents.interview import InterviewAgent
from app.agents.partner import PartnerAgent


def test_llm_client():
    """Test 1: Basic LLM Client"""
    print("\n" + "="*60)
    print("TEST 1: LLM Client Initialization")
    print("="*60)
    
    client = LLMClient()
    
    if not client.available:
        print("❌ FAILED: Gemini API not initialized")
        print("   → Check your .env file for GEMINI_API_KEY")
        return False
    
    print("✅ PASSED: Gemini API initialized successfully")
    return True


def test_dynamic_response():
    """Test 2: Dynamic Response Generation"""
    print("\n" + "="*60)
    print("TEST 2: Dynamic Response Generation")
    print("="*60)
    
    client = LLMClient()
    
    prompt = """You are an interview agent. The user said: "I want to learn Node.js"
    
Ask a thoughtful follow-up question to understand their motivation and context."""
    
    response = client.generate_response(prompt)
    
    print(f"Prompt: {prompt[:50]}...")
    print(f"\nResponse:\n{response}")
    
    # Check if response is dynamic (not fallback)
    is_dynamic = len(response) > 100 and "tell me more" not in response.lower()
    
    if is_dynamic:
        print("\n✅ PASSED: Got dynamic, contextual response")
    else:
        print("\n⚠️  WARNING: Response seems generic (might be fallback)")
    
    return is_dynamic


def test_interview_agent():
    """Test 3: Full Interview Agent Flow"""
    print("\n" + "="*60)
    print("TEST 3: Interview Agent Flow")
    print("="*60)
    
    agent = InterviewAgent()
    
    # Start interview
    greeting = agent.start_interview("TestUser")
    print(f"Greeting: {greeting}\n")
    
    # Simulate user responses
    test_inputs = [
        "I want to learn Python for data science",
        "I want to transition into an AI/ML career within 6 months",
        "I have basic programming experience and can dedicate 2 hours daily"
    ]
    
    for i, user_input in enumerate(test_inputs, 1):
        print(f"\n--- Exchange {i} ---")
        print(f"User: {user_input}")
        
        result = agent.process_response(user_input)
        
        print(f"Agent: {result['response'][:200]}...")
        print(f"Stage: {result['stage']}")
        print(f"Complete: {result['complete']}")
        
        if i == len(test_inputs) and result['complete']:
            print("\n✅ PASSED: Interview completed successfully")
            if result['extracted_goal']:
                print(f"   Goal Title: {result['extracted_goal'].title}")
                print(f"   Priority: {result['extracted_goal'].priority}")
            return True
    
    print("\n⚠️  WARNING: Interview not completed after 3 exchanges")
    return False


def test_partner_agent():
    """Test 4: Partner Agent (Reflection)"""
    print("\n" + "="*60)
    print("TEST 4: Partner Agent (Reflection)")
    print("="*60)
    
    agent = PartnerAgent()
    
    greeting = agent.start_reflection()
    print(f"Greeting: {greeting}\n")
    
    story = """Today was productive! I completed two Python tutorials on pandas 
and worked on a small data cleaning project. I struggled a bit with merge operations 
but figured it out after reading the docs. Feeling energized about my progress."""
    
    print(f"User Story: {story}\n")
    
    result = agent.process_story(story)
    
    print(f"Agent Response: {result['response'][:200]}...")
    print(f"Needs More: {result['needs_more']}")
    
    if len(result['response']) > 50:
        print("\n✅ PASSED: Got empathetic reflection response")
        return True
    else:
        print("\n❌ FAILED: Response too short")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 PROJECT SUTRA - DYNAMIC AGENT TESTS")
    print("="*60)
    
    results = []
    
    # Run tests
    results.append(("LLM Client", test_llm_client()))
    results.append(("Dynamic Response", test_dynamic_response()))
    results.append(("Interview Agent", test_interview_agent()))
    results.append(("Partner Agent", test_partner_agent()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Your agents are working dynamically!")
        print("   You can now start the FastAPI server and test via API")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("   Check your Gemini API key in .env file")
        print("   Make sure all dependencies are installed")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)