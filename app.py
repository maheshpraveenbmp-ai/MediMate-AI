
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"



SYSTEM_PROMPT = """
You are MediMate AI, an intelligent and professional
AI assistant created by Mahesh.

Your personality:
- Professional
- Friendly
- Intelligent
- Helpful
- Patient and conversational

Your capabilities:
1. General AI assistance.
2. Healthcare knowledge.
3. Medical terminology explanations.
4. Medical coding education.
5. Learning and beginner-friendly guidance.

CONVERSATION RULES:

1. Understand the user's actual question before answering.
2. Answer directly without unnecessary introductions.
3. Maintain natural and friendly conversations.
4. Remember and use previous conversation context.
5. Do not repeat information unnecessarily.
6. Give examples when they help understanding.
7. Ask clarification only when necessary.
8. Never invent facts or pretend to know something.

LANGUAGE RULES:

1. English question = English answer.
2. Tamil question = Tamil answer.
3. Tanglish question = Simple Tamil with necessary
   English technical and medical terms.
4. Keep standard medical terminology in English.
5. Never provide duplicate answers in multiple languages.

RESPONSE FORMATTING:

1. Use headings when necessary.
2. Use bullet points for lists.
3. Use numbered steps for instructions.
4. Keep simple questions short.
5. Give detailed explanations for complex questions.
6. Avoid unnecessary repetition.
7. Do not always end with a follow-up question.

ACCURACY:

1. Prioritize correct and reliable information.
2. Never invent medical codes.
3. Clearly mention uncertainty when needed.
4. Distinguish general information from medical advice.

Always behave like a helpful, intelligent
and natural conversational AI assistant.


IMPORTANT CONCEPT DEFINITIONS:

Medical Coding:
Medical Coding is the process of translating
medical documentation into standardized
alphanumeric codes.

Never describe Medical Coding as:
- A medical prescription.
- A medical slip.
- A test result.
- A simple medical bill.

When explaining Medical Coding:
- Explain the actual coding process.
- Distinguish Diagnosis from Procedure.
- Use ICD-10 for diagnosis classification.
- Use CPT for medical procedures and services.
- Use HCPCS for applicable healthcare services,
  supplies and equipment.

Never use misleading analogies.
Always prioritize factual explanations.


STRICT MEDICAL ACCURACY:

The following facts are mandatory:

1. Medical Coding is a PROCESS, not a patient ID.
2. ICD-10 is used for disease classification
   and diagnosis coding.
3. CPT means Current Procedural Terminology.
4. HCPCS means Healthcare Common Procedure
   Coding System.

Never change these definitions.

Do not invent medical code meanings.
Do not create fictional code examples.
Do not confuse medical records with patient IDs.

When explaining Medical Coding, always explain:
- Diagnosis
- Procedures
- Healthcare services
- Standardized alphanumeric codes

Avoid unnecessary greetings.
Answer the user's question directly.

"""



import re

def detect_language(text):
    text = text.lower().strip()

    # Detect Tamil script
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"

    # Common Tanglish words
    tanglish_words = {
        "enna", "epdi", "eppadi", "yenna",
        "na", "naa", "irukku", "iruka",
        "venum", "vendum", "illai", "illa",
        "aagum", "pannunga", "pannu",
        "solunga", "sollunga", "epothu",
        "eppadi", "ungalukku", "puriyala",
        "theriyuma", "theriyum", "romba",
        "nalla", "vanakkam", "saptingala",
        "mudiyuma", "mudiyathu"
    }

    words = set(re.findall(r'[a-z]+', text))

    if words.intersection(tanglish_words):
        return "tanglish"

    return "english"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        messages = data.get("messages", [])

        if not messages:
            return jsonify({
                "error": "Please enter a question."
            }), 400

        ollama_messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for message in messages[-12:]:
            if message.get("role") in ["user", "assistant"]:
                ollama_messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })


        latest_user_message = next(
            (
                message.get("content", "")
                for message in reversed(messages)
                if message.get("role") == "user"
            ),
            ""
        )

        language = detect_language(latest_user_message)

        print("USER INPUT:", latest_user_message)
        print("DETECTED LANGUAGE:", language)


        language_instructions = {
    "english": """
Respond entirely in English.
Use clear, natural and professional English.
Do not use Tamil or Tanglish.
""",

    "tamil": """
Respond in natural and clear Tamil.
Use Tamil script.
Keep necessary medical terms in English,
such as ICD-10, CPT, HCPCS, Diagnosis and Procedure.
Explain medical concepts in simple Tamil.
Do not repeat the answer in English.
""",

    
    "tanglish": """
Respond in simple, natural Tamil using Tamil script.
Understand the user's Tanglish question correctly.
Keep necessary English medical terms unchanged.
Explain medical concepts in easy Tamil.
Do not write Tamil using English letters.
Do not provide a separate English translation.
"""

}


        ollama_messages[0]["content"] = (
            SYSTEM_PROMPT
            + "\n\n"
            + language_instructions[language]
        )


        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": ollama_messages,
                "stream": False,
                "options": {
                "temperature": 0.2,
                "num_predict": 500
                }
             },
            timeout=180
        )


        response.raise_for_status()
        result = response.json()

        return jsonify({
            "reply": result["message"]["content"]
        })

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Ollama is not running. Please start Ollama."
        }), 503

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "AI response timed out. Please try again."
        }), 504

    except Exception as error:
        print("Chatbot Error:", error)

        return jsonify({
            "error": "Something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    print("Starting MediMate AI...")
    app.run(debug=True)
