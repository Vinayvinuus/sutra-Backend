"""
Environment diagnostic tool to debug API key issues
"""
import os
from pathlib import Path
from dotenv import load_dotenv

print("="*60)
print("🔍 ENVIRONMENT DIAGNOSTIC TOOL")
print("="*60)

# 1. Check current directory
print(f"\n1️⃣  Current working directory:")
print(f"   {os.getcwd()}")

# 2. Check for .env file
env_locations = [
    Path('.env'),
    Path('.') / '.env',
    Path(__file__).parent / '.env',
]

print(f"\n2️⃣  Checking .env file locations:")
env_found = None
for loc in env_locations:
    exists = loc.exists()
    abs_path = loc.resolve()
    print(f"   {'✅' if exists else '❌'} {abs_path}")
    if exists and not env_found:
        env_found = abs_path

if not env_found:
    print("\n❌ ERROR: No .env file found!")
    print("   Create one with: echo GEMINI_API_KEY=your_key > .env")
    exit(1)

# 3. Load .env
print(f"\n3️⃣  Loading .env from: {env_found}")
load_dotenv(dotenv_path=env_found, override=True)

# 4. Read .env file directly
print(f"\n4️⃣  Contents of .env file:")
try:
    with open(env_found, 'r') as f:
        lines = f.readlines()
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if line and not line.startswith('#'):
                if 'GEMINI_API_KEY' in line:
                    # Mask the key
                    if '=' in line:
                        key, val = line.split('=', 1)
                        masked = val[:10] + '...' + val[-4:] if len(val) > 14 else '***'
                        print(f"   Line {i}: {key}={masked}")
                        print(f"   Key length: {len(val)} chars")
                else:
                    print(f"   Line {i}: {line}")
except Exception as e:
    print(f"   ❌ Error reading file: {e}")

# 5. Check environment variables
print(f"\n5️⃣  Environment variable status:")
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    print(f"   ✅ GEMINI_API_KEY is set")
    print(f"   Length: {len(api_key)} characters")
    print(f"   Starts with: {api_key[:10]}...")
    print(f"   Ends with: ...{api_key[-4:]}")
    
    # Check if key looks valid
    if len(api_key) < 30:
        print(f"   ⚠️  WARNING: Key seems too short (should be 39+ chars)")
    if not api_key.startswith('AIza'):
        print(f"   ⚠️  WARNING: Key doesn't start with 'AIza'")
else:
    print(f"   ❌ GEMINI_API_KEY not found in environment")

# 6. Test Gemini API
print(f"\n6️⃣  Testing Gemini API:")
if api_key:
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Try a simple generation
        response = model.generate_content("Say 'API test successful' in exactly those words")
        
        if response and response.text:
            print(f"   ✅ API call successful!")
            print(f"   Response: {response.text[:100]}")
        else:
            print(f"   ⚠️  API call returned empty response")
    except Exception as e:
        print(f"   ❌ API call failed: {e}")
        print(f"\n   This usually means:")
        print(f"   1. The API key is invalid or incomplete")
        print(f"   2. The API key doesn't have permission")
        print(f"   3. You need to enable the Gemini API in Google Cloud Console")
else:
    print(f"   ⏭️  Skipped (no API key found)")

# 7. Recommendations
print(f"\n" + "="*60)
print(f"📋 RECOMMENDATIONS")
print(f"="*60)

if not api_key:
    print(f"❌ Your .env file exists but GEMINI_API_KEY is not being loaded")
    print(f"   Solutions:")
    print(f"   1. Check for extra spaces: GEMINI_API_KEY=value (no spaces around =)")
    print(f"   2. No quotes needed: GEMINI_API_KEY=AIza... (not 'AIza...' or \"AIza...\")")
    print(f"   3. Try regenerating the API key at: https://makersuite.google.com/app/apikey")
elif len(api_key) < 30:
    print(f"⚠️  Your API key seems incomplete")
    print(f"   Expected length: 39+ characters")
    print(f"   Your length: {len(api_key)} characters")
    print(f"   Get a new key at: https://makersuite.google.com/app/apikey")
else:
    print(f"✅ Everything looks good! The API should work.")
    print(f"   If you still see errors, it might be a temporary API issue.")

print(f"\n" + "="*60)