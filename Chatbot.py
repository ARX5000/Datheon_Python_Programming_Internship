import json
import re
from pathlib import Path
from typing import Any

STOPWORDS: set[str] = {
    "a",
    "an",
    "are",
    "do",
    "does",
    "for",
    "how",
    "i",
    "in",
    "is",
    "my",
    "of",
    "on",
    "the",
    "to",
    "what",
    "when",
    "where",
    "will",
    "your",
}

EXIT_COMMANDS: set[str] = {"bye", "exit", "quit"}


def load_faq_data(filepath: str = "sample_faq.json") -> dict[str, Any]:
    path = Path(filepath)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path

    if not path.exists():
        raise FileNotFoundError(f"FAQ dataset not found at: {path.resolve()}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("FAQ dataset must be a JSON object with 'greetings' and 'faqs'.")

    return data


def normalize_text(text: str) -> str:
    lowered = text.lower().strip()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", lowered)
    return re.sub(r"\s+", " ", cleaned).strip()


def build_greeting_pattern(greetings: list[str]) -> re.Pattern[str] | None:
    phrases = [
        re.escape(normalize_text(g))
        for g in greetings
        if isinstance(g, str) and normalize_text(g)
    ]
    if not phrases:
        return None
    joined = "|".join(sorted(phrases, key=len, reverse=True))
    return re.compile(rf"\b(?:{joined})\b", flags=re.IGNORECASE)


def extract_keywords(question: str) -> list[str]:
    tokens = normalize_text(question).split()
    return [tok for tok in tokens if tok not in STOPWORDS and len(tok) > 1]


def compile_faq_rules(faqs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    compiled: list[dict[str, Any]] = []

    for item in faqs:
        question = str(item.get("question", "")).strip()
        answer = str(item.get("answer", "")).strip()
        if not question or not answer:
            continue

        keywords = extract_keywords(question)
        keyword_patterns = [
            re.compile(rf"\b{re.escape(kw)}s?\b", flags=re.IGNORECASE)
            for kw in keywords
        ]

        compiled.append(
            {
                "question": question,
                "answer": answer,
                "keywords": keywords,
                "patterns": keyword_patterns,
            }
        )

    return compiled


def match_faq(
    normalized_input: str,
    compiled_faqs: list[dict[str, Any]],
) -> tuple[str | None, str]:
    best_answer: str | None = None
    best_topic = "fallback"
    best_score = 0

    for rule in compiled_faqs:
        keywords: list[str] = rule["keywords"]
        patterns: list[re.Pattern[str]] = rule["patterns"]
        if not patterns:
            continue

        matches = sum(1 for pat in patterns if pat.search(normalized_input))
        if matches == 0:
            continue

        threshold = 1 if len(keywords) <= 2 else max(2, (len(keywords) + 1) // 2)
        if matches >= threshold:
            score = matches / len(keywords)
            if (matches, score) > (best_score, 0.0):
                best_score = matches
                best_answer = rule["answer"]
                best_topic = rule["question"]

    return best_answer, best_topic


def respond(
    user_input: str,
    greeting_regex: re.Pattern[str] | None,
    compiled_faqs: list[dict[str, Any]],
    state: str,
) -> tuple[str, str]:
    normalized = normalize_text(user_input)
    if not normalized:
        return "Please enter a question or type 'exit' to end the chat.", state

    faq_answer, matched_question = match_faq(normalized, compiled_faqs)
    if faq_answer:
        return f"{faq_answer} (Matched FAQ: {matched_question})", "resolved"

    if greeting_regex and greeting_regex.search(normalized):
        return (
            "Hello! I can help with operating hours, internship project submissions, "
            "and certificates. What would you like to know?",
            "intent_identified",
        )

    return (
        "Sorry, I couldn't find an exact match for that question. Try asking about "
        "hours of operation, project submission, or certificates, or type 'exit' to quit.",
        "fallback",
    )


def run_chatbot(faq_file: str = "sample_faq.json") -> None:
    data = load_faq_data(faq_file)
    greetings = data.get("greetings") if isinstance(data.get("greetings"), list) else []
    faqs = data.get("faqs") if isinstance(data.get("faqs"), list) else []

    greeting_regex = build_greeting_pattern(greetings)
    compiled_faqs = compile_faq_rules(faqs)
    state = "greeting"

    print("Assistant started. Type 'bye', 'exit', or 'quit' to end.\n")

    while True:
        try:
            raw_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Conversation ended. Goodbye!")
            break

        if raw_input.strip().lower() in EXIT_COMMANDS:
            print("Assistant: Goodbye! Best of luck with your internship.")
            break

        reply, state = respond(raw_input, greeting_regex, compiled_faqs, state)
        print(f"Assistant [{state}]: {reply}\n")


if __name__ == "__main__":
    run_chatbot("sample_faq.json")