
import os
from dotenv import load_dotenv
from langchain_community.tools import TavilySearchResults

# Load env vars
load_dotenv()

def test_search():
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("ERROR: TAVILY_API_KEY not found in environment variables.")
        return

    print(f"TAVILY_API_KEY found: {api_key[:4]}...{api_key[-4:]} (masked)")

    tool = TavilySearchResults(max_results=1)
    try:
        # Try a simple search
        result = tool.invoke("test query")
        print("Search successful!")
        print("Result:", result)
    except Exception as e:
        print("Search failed with error:")
        print(e)

if __name__ == "__main__":
    test_search()
