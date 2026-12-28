
from app.intelligence.llm import get_llm

def test_llm_connection():
    print("\nInitializing Gemini...")

    llm = get_llm()

    print("LLM type:", type(llm))
    print("LLM initialized:", llm is not None)

    assert llm is not None

    print("Gemini initialization successful!")


if __name__ == "__main__":
    test_llm_connection()
