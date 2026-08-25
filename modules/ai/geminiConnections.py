"""
Gemini AI connections using the new google-genai SDK (replaces deprecated google-generativeai).
"""

from google import genai
from google.genai import types
from config.secrets import llm_model, llm_api_key
from config.settings import showAiErrorAlerts
from modules.helpers import print_lg, critical_error_log, convert_to_json
from modules.ai.prompts import *
from typing import Literal


def gemini_create_client():
    """
    Configures the Gemini client using the new google-genai SDK.
    Returns a configured genai.Client object or None on error.
    """
    try:
        print_lg("Configuring Gemini client (google-genai SDK)...")
        if not llm_api_key or "YOUR_API_KEY" in llm_api_key:
            raise ValueError("Gemini API key is not set. Please set it in `config/secrets.py`.")

        client = genai.Client(api_key=llm_api_key)

        # Quick validation — list models
        models = [m.name for m in client.models.list()]
        print_lg(f"Available Gemini models (first 5): {models[:5]}")

        # Check if our model is available (flexible match)
        model_short = llm_model.replace("models/", "")
        if not any(model_short in m for m in models):
            print_lg(f"⚠️ Model '{llm_model}' not found in list — attempting anyway.")

        print_lg("---- SUCCESSFULLY CONFIGURED GEMINI CLIENT (google-genai) ----")
        print_lg(f"Using Model: {llm_model}")
        return client

    except Exception as e:
        error_message = "Error occurred while configuring Gemini client."
        critical_error_log(error_message, e)
        return None


def gemini_completion(client, prompt: str, is_json: bool = False) -> dict | str:
    """
    Generates content using the Gemini model via new google-genai SDK.
    """
    if not client:
        raise ValueError("Gemini client is not available!")

    try:
        print_lg("Calling Gemini API for completion...")
        response = client.models.generate_content(
            model=llm_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT",        threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH",       threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
                ]
            )
        )

        result = response.text
        if not result:
            raise ValueError("Gemini returned an empty response.")

        if is_json:
            if result.startswith("```json"):
                result = result[7:]
            if result.startswith("```"):
                result = result[3:]
            if result.endswith("```"):
                result = result[:-3]
            return convert_to_json(result.strip())

        return result

    except Exception as e:
        critical_error_log("Error occurred while getting Gemini completion!", e)
        return {"error": str(e)}


def gemini_extract_skills(client, job_description: str) -> list[str] | None:
    """
    Extracts skills from a job description using Gemini.
    """
    try:
        print_lg("Extracting skills from job description using Gemini...")
        prompt = extract_skills_prompt.format(job_description) + \
                 "\n\nImportant: Respond with only the JSON object, without any markdown formatting or other text."
        return gemini_completion(client, prompt, is_json=True)
    except Exception as e:
        critical_error_log("Error occurred while extracting skills with Gemini!", e)
        return {"error": str(e)}


def gemini_answer_question(
    client,
    question: str,
    options: list[str] | None = None,
    question_type: Literal['text', 'textarea', 'single_select', 'multiple_select'] = 'text',
    job_description: str = None,
    about_company: str = None,
    user_information_all: str = None
) -> str:
    """
    Answers a LinkedIn Easy Apply question using Gemini AI.
    """
    try:
        print_lg(f"Answering question using Gemini AI: {question}")
        user_info = user_information_all or ""
        prompt = ai_answer_prompt.format(user_info, question)

        if options and (question_type in ['single_select', 'multiple_select']):
            options_str = "OPTIONS:\n" + "\n".join([f"- {option}" for option in options])
            prompt += f"\n\n{options_str}"
            if question_type == 'single_select':
                prompt += "\n\nPlease select exactly ONE option from the list above."
            else:
                prompt += "\n\nYou may select MULTIPLE options from the list above if appropriate."

        if job_description:
            prompt += f"\n\nJOB DESCRIPTION:\n{job_description}"

        if about_company:
            prompt += f"\n\nABOUT COMPANY:\n{about_company}"

        return gemini_completion(client, prompt)

    except Exception as e:
        critical_error_log("Error occurred while answering question with Gemini!", e)
        return {"error": str(e)}
