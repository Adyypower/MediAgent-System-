from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

def list_models():
    output = []
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            output.append("Error: GOOGLE_API_KEY not found.")
        else:
            client = genai.Client(api_key=api_key)
            output.append("Listing models...")
            # Pager object might not be directly iterable in some versions or returns objects
            # trying standard iteration
            for m in client.models.list():
                output.append(f"Model: {m.name}")
                if hasattr(m, 'supported_generation_methods'):
                    output.append(f" - Methods: {m.supported_generation_methods}")
                    
    except Exception as e:
        output.append(f"Error listing models: {e}")
        
    with open("models.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))

if __name__ == "__main__":
    list_models()
