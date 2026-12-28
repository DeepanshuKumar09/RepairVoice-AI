
from langchain_google_genai import ChatGoogleGenerativeAI

from app.utils.config import GOOGLE_API_KEY, GEMINI_MODEL
from app.intelligence.schemas import RepairDetails
from app.intelligence.prompts import DETAIL_EXTRACTION_PROMPT


def get_llm():
    """Initialize Gemini."""

    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_GEMINI_API_KEY":
        raise ValueError("Google API key is missing in .env.")

    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
    )


def extract_repair_details(customer_message, conversation=""):
    """Extract validated structured repair details."""

    llm = get_llm()
    structured_llm = llm.with_structured_output(RepairDetails)

    prompt = DETAIL_EXTRACTION_PROMPT.format(
        conversation=conversation or "No previous conversation.",
        customer_message=customer_message,
    )

    return structured_llm.invoke(prompt)


def stream_repair_response(customer_message, conversation=""):
    """Stream a conversational response from Gemini."""

    llm = get_llm()

    prompt = f"""
    You are RepairVoice AI, a professional home appliance repair assistant.

    Previous conversation:
    {conversation or "No previous conversation."}

    Latest customer message:
    {customer_message}

    Respond naturally and briefly in the customer's language.
    Do not invent repair prices or technical information.
    """

    for chunk in llm.stream(prompt):
        if chunk.content:
            yield chunk.content
