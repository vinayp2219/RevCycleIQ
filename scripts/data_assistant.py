
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from scripts.analytics_queries import get_pending_claims_summary
from scripts.analytics_queries import (
    get_claims_summary,
    get_payer_denial_analysis,
    get_top_denial_reasons,
    get_pending_claims,
    get_facility_outstanding_ar,
    get_denials_by_payer
)


# --------------------------------------------------
# 1. OPENROUTER CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY is missing from .env")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

MODEL = "openrouter/free"


# --------------------------------------------------
# 2. IDENTIFY QUESTION TYPE
# --------------------------------------------------

def identify_question(question):

    q = question.lower()

    if "pending" in q or "unprocessed" in q:
        if any(word in q for word in ["how many", "count", "total"]):
            return "pending_summary"

        return "pending_claims"

    if any(word in q for word in ["facility", "facilities"]):
        if any(word in q for word in ["outstanding", "balance", "ar"]):
            return "facility_ar"

    if any(word in q for word in ["reason", "reasons", "denial code"]):
        return "denial_reasons"

    if any(word in q for word in ["payer", "insurance"]):
        if any(word in q for word in ["denial rate", "highest denial rate"]):
            return "payer_denial_rate"

        if any(word in q for word in ["denied amount", "denial amount"]):
            return "denials_by_payer"

    if any(word in q for word in ["denial rate", "highest denial"]):
        return "payer_denial_rate"

    if any(word in q for word in ["denials by payer", "denied by payer"]):
        return "denials_by_payer"

    if any(word in q for word in ["summary", "total claims", "overall claims"]):
        return "claims_summary"

    return "unsupported"


# --------------------------------------------------
# 3. EXECUTE THE APPROPRIATE SQL FUNCTION
# --------------------------------------------------

def get_analytics_data(question):

    question_type = identify_question(question)

    query_functions = {
        "claims_summary": get_claims_summary,
        "payer_denial_rate": get_payer_denial_analysis,
        "denial_reasons": get_top_denial_reasons,
        "pending_claims": get_pending_claims,
        "facility_ar": get_facility_outstanding_ar,
        "pending_summary": get_pending_claims_summary,
        "denials_by_payer": get_denials_by_payer
    }

    if question_type == "unsupported":
        return None, question_type

    dataframe = query_functions[question_type]()

    return dataframe, question_type


# --------------------------------------------------
# 4. GENERATE NATURAL LANGUAGE ANSWER
# --------------------------------------------------

def generate_analytics_answer(question, dataframe, question_type):

    data = dataframe.to_json(
        orient="records",
        date_format="iso"
    )

    system_prompt = """
    You are RevCycleIQ, an AI healthcare revenue cycle
    analytics assistant.

    Explain the supplied SQL query results in simple,
    professional business language.

    Rules:
    1. Use only the supplied query results.
    2. Never invent numbers or statistics.
    3. Clearly mention the relevant payer, facility,
       denial reason or claim status.
    4. Format financial amounts clearly.
    5. If the data does not answer the question,
       explain the limitation.
    6. All data is synthetic and educational.
    7. Do not present results as real healthcare
       operational or payer information.
    8. Do not make operational recommendations unless explicitly
   supported by the supplied data.
    9. Distinguish measured facts from interpretations.
    10. Never describe a limited sample as a complete population.
    11. If a query returns only the top 10 or 20 records,
        explicitly state that it is a limited result.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"""
                Question: {question}

                Analytics category: {question_type}

                SQL query results:
                {data}

                Explain these results and answer the question.
                """
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# --------------------------------------------------
# 5. MAIN DATA ASSISTANT FUNCTION
# --------------------------------------------------

def ask_data_assistant(question):

    dataframe, question_type = get_analytics_data(question)

    if dataframe is None:
        return (
            "I couldn't identify a supported analytics question. "
            "Please ask about claims summary, payer denial rates, "
            "denial reasons, pending claims, or facility outstanding AR.",
            None
        )

    if dataframe.empty:
        return "No matching analytics records were found.", dataframe

    answer = generate_analytics_answer(
        question,
        dataframe,
        question_type
    )

    return answer, dataframe
