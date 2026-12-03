import os
import logging

from google import genai
from dotenv import load_dotenv

from prompt import SYSTEM_PROMPT


# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# GEMINI CLIENT
# ==========================================

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your .env file."
    )

client = genai.Client(api_key=API_KEY)


# ==========================================
# HEALTHCARE CHATBOT RESPONSE
# ==========================================

def careguide_chat(user_question):

    if not user_question or not user_question.strip():
        raise ValueError("Please enter a healthcare question.")

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=user_question.strip(),
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.2,
                "max_output_tokens": 1600
            }
        )

        if not response or not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        logger.info("Gemini response generated successfully.")

        return response.text.strip()

    except Exception:

        logger.exception(
            "Gemini healthcare response generation failed."
        )

        raise