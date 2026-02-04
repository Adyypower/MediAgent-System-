import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def test_model():
    print("Testing Gemini model...")
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0)
        response = llm.invoke("Hello, are you working?")
        print("Model response:", response.content)
        print("SUCCESS: Model invoked successfully without 404 or 429 errors.")
    except Exception as e:
        print("Model invocation failed:")
        print(e)
        
if __name__ == "__main__":
    test_model()
