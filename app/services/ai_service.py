import json
import re
import requests
from collections import Counter
from flask import current_app

STOPWORDS = {
    "the","a","an","and","or","but","is","are","was","were","be","been","being",
    "of","to","in","on","for","with","as","by","from","at","this","that","these",
    "those","it","its","into","about","than","then","their","there","they","them",
    "we","you","your","our","can","may","will","would","should","could","has","have",
    "had","do","does","did","not","no","yes","if","which","what","when","where","how",
    "why","who","also","such","more","most","other","some","any","each","all","both",
    "between","through","during","over","under","after","before","up","down","out",
    "only","very","often","used","use","using","one","two","three","first","second",
    "new","many","much","important"
}

def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()

def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", clean_text(text))
    return [p.strip() for p in parts if len(p.strip().split()) >= 7]

def extract_keywords(text, limit=12):
    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    counts = Counter(w for w in words if w not in STOPWORDS)
    return [w for w, _ in counts.most_common(limit)]

def make_summary_points(text, count=7):
    sents = sentences(text)
    if not sents:
        return ["The PDF did not contain enough readable sentences for a structured summary."]

    keywords = set(extract_keywords(text, 20))
    scored = []
    for index, sentence in enumerate(sents):
        words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", sentence.lower())
        useful = sum(1 for w in words if w not in STOPWORDS)
        keyword_hits = sum(1 for w in words if w in keywords)
        score = useful * 0.5 + keyword_hits * 2 + min(len(words), 30) / 30
        scored.append((score, index, sentence))

    top = sorted(scored, reverse=True)[:count]
    top.sort(key=lambda x: x[1])
    points, seen = [], set()

    for _, _, sentence in top:
        if sentence.lower() not in seen:
            seen.add(sentence.lower())
            points.append(sentence)

    return points

def make_topics(text, count=7):
    keywords = extract_keywords(text, 20)
    if not keywords:
        return ["Main concepts", "Definitions", "Examples", "Key points"]

    return [
        f"{word.title()} — revise its definition, role and examples from the material."
        for word in keywords[:count]
    ]

def make_questions(text, count=7):
    topics = extract_keywords(text, 12)

    if not topics:
        return [
            "What is the main idea of this material?",
            "Which concepts are most important for the exam?",
            "Explain the key definition in your own words.",
            "Give one example from the material.",
            "How are the main concepts related?",
        ]

    templates = [
        "What is {t}, and why is it important?",
        "Explain {t} with a suitable example.",
        "What are the key characteristics of {t}?",
        "How does {t} work according to the material?",
        "What is the difference between {t} and related concepts?",
        "Where can {t} be applied?",
        "What exam point about {t} should a student remember?",
    ]

    return [
        templates[i % len(templates)].format(t=t.title())
        for i, t in enumerate(topics[:count])
    ]

def make_mcqs(text, count=5):
    topics = extract_keywords(text, 8) or ["the main concept"]
    mcqs = []

    for topic in topics[:count]:
        options = [
            f"Core concept related to {topic}",
            f"An unrelated idea about {topic}",
            "A random example not supported by the material",
            "A definition of a different concept",
        ]

        mcqs.append({
            "q": f"Which option best represents the study focus of “{topic.title()}”?",
            "options": options,
            "answer": options[0],
        })

    return mcqs

def demo_analysis(text):
    return {
        "summary": make_summary_points(text),
        "topics": make_topics(text),
        "questions": make_questions(text),
        "mcqs": make_mcqs(text),
    }

def build_prompt(text):
    return """You are SmartStudy AI, an educational study assistant.
Analyze the supplied study material faithfully.

Return ONLY valid JSON:
{
  "summary": ["7 short useful summary points"],
  "topics": ["7 important topics with a short explanation"],
  "questions": ["7 important exam/practice questions"],
  "mcqs": [{"q":"question","options":["A","B","C","D"],"answer":"exact correct option"}]
}

Rules:
- Use only information supported by the material.
- Summary MUST be an array of short bullet-style points, not one paragraph.
- Generate exactly 7 summary points, 7 topics and 7 important questions.
- Generate 5 MCQs with exactly 4 options.
- The answer must exactly match one option.
- Questions must be specific to the supplied material.
- Do not use markdown fences.

Study material:
""" + text[:30000]

def normalize_result(result):
    summary = result.get("summary", [])

    if isinstance(summary, str):
        summary = [
            x.strip(" •-\t")
            for x in re.split(r"[\n•]+", summary)
            if x.strip()
        ]

    return {
        "summary": summary,
        "topics": result.get("topics", []),
        "questions": result.get("questions", []),
        "mcqs": result.get("mcqs", []),
    }

def openai_analysis(text):
    from openai import OpenAI

    key = current_app.config["OPENAI_API_KEY"]
    if not key:
        raise RuntimeError("OPENAI_API_KEY is missing.")

    client = OpenAI(api_key=key)
    response = client.responses.create(
        model=current_app.config["OPENAI_MODEL"],
        input=build_prompt(text),
    )

    return normalize_result(json.loads(response.output_text))

def ollama_analysis(text):
    response = requests.post(
        current_app.config["OLLAMA_URL"],
        json={
            "model": current_app.config["OLLAMA_MODEL"],
            "prompt": build_prompt(text),
            "stream": False,
        },
        timeout=120,
    )

    response.raise_for_status()
    raw = response.json()["response"].strip()

    if raw.startswith("```"):
        raw = raw.replace("```json", "").replace("```", "").strip()

    return normalize_result(json.loads(raw))

def analyze(text):
    provider = current_app.config["AI_PROVIDER"].lower()

    if provider == "openai":
        return openai_analysis(text)

    if provider == "ollama":
        return ollama_analysis(text)

    return demo_analysis(text)
