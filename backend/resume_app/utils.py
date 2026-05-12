import json
import re
import requests
import pdfplumber

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3:8b"


def extract_text_from_pdf(pdf_path: str) -> str:
    text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)


def clean_text(text: str, max_chars: int = 12000) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text[:max_chars]


def ask_ollama_structured(prompt: str, schema: dict) -> dict:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": schema,
        "options": {
            "num_predict": 450,
            "temperature": 0.2,
            "top_k": 20,
            "top_p": 0.9
        }
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()

    data = response.json()
    raw = data.get("response", "{}")

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "strengths": [],
            "weak_points": [],
            "ats_suggestions": [],
            "better_wording": [],
            "score": 0,
            "summary": "Model returned invalid JSON."
        }



# import pdfplumber
# import requests

# OLLAMA_URL = "http://localhost:11434/api/generate"
# MODEL_NAME = "llama3:8b"


# def extract_text_from_pdf(pdf_path):
#     text = ""

#     with pdfplumber.open(pdf_path) as pdf:
#         for page in pdf.pages:
#             page_text = page.extract_text()

#             if page_text:
#                 text += page_text + "\n"

#     return text


# def ask_ollama(prompt):

#     payload = {
#         "model": MODEL_NAME,
#         "prompt": prompt,
#         "stream": False
#     }

#     response = requests.post(OLLAMA_URL, json=payload)

#     data = response.json()

#     return data.get("response", "")
