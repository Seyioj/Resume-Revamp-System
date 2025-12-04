import google.generativeai as genai
import os
from dotenv import load_dotenv

# 1. Load environment variables
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ ERROR: API Key not found in .env file!")
    exit()

print(f"✅ API Key found: {api_key[:5]}...{api_key[-5:]}")

# 2. Configure the library
genai.configure(api_key=api_key)

# 3. List available models
print("\n🔍 Checking available models for your API key...")
try:
    available_models = []
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"  - Found: {m.name}")
            available_models.append(m.name)
    
    # 4. Try to generate content with Flash
    print("\n🧪 Attempting to connect to gemini-1.5-flash...")
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Hello, simply reply with 'Connected!'")
    print(f"✅ SUCCESS! Response: {response.text}")

except Exception as e:
    print(f"\n❌ FAILED. Error details:\n{e}")