
import re

def detect_language(text):
    text = text.lower().strip()

    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"

    tanglish_words = {
        "enna", "epdi", "eppadi", "yenna",
        "naa", "irukku", "iruka",
        "venum", "vendum", "illai", "illa",
        "aagum", "pannunga", "pannu",
        "solunga", "sollunga", "ungalukku",
        "puriyala", "theriyuma", "theriyum",
        "romba", "nalla", "vanakkam",
        "mudiyuma", "mudiyathu"
    }

    words = set(re.findall(r'[a-z]+', text))

    if words.intersection(tanglish_words):
        return "tanglish"

    return "english"


tests = [
    "hi",
    "What is ICD-10?",
    "மெடிக்கல் கோடிங் என்றால் என்ன?",
    "Medical coding na enna?",
    "ICD-10 என்றால் என்ன?",
    "ICD-10 na enna?"
]

for text in tests:
    print(text, "=", detect_language(text))
