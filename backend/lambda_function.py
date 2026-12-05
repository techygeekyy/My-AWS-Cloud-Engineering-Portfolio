import json
import os
import re
import urllib.request
import urllib.error

with open("knowledge_base.json", "r", encoding="utf-8") as f:
    KNOWLEDGE_BASE = json.load(f)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODELS_CASCADE = [
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]

STOP_WORDS = {
    "the", "is", "are", "was", "were", "what", "who", "where", "when", "why", "how",
    "can", "you", "your", "his", "her", "him", "tell", "me", "about", "please", "give",
    "for", "and", "with", "that", "this", "from", "have", "has", "had", "not", "but",
    "let", "lets", "want", "need", "some", "any", "into", "out", "now", "get", "see", "tonight", "show", "list"
}

OUT_OF_SCOPE_REPLY = (
    "I'm Amol Raut's Portfolio Assistant, so I can only answer questions related to his "
    "**AWS & DevOps projects, technical skills, experience, resume, or contact details**. "
    "Feel free to ask about any of those, or use the Contact Form on this page to connect with Amol directly!"
)

FAST_TRACK_QA = {
    "greeting": (
        "Hello! I'm **Amol Raut's AI Portfolio Assistant (v2.0 Serverless GenAI RAG)**. "
        "Ask me anything about Amol's 8+ years of IT & Cloud/DevOps experience, 10 AWS projects, Terraform IaC, Docker/Kubernetes, notice period, CTC, or contact details!"
    ),
    "identity": (
        "I am **Amol Raut's Virtual AI Portfolio Assistant (v2.0)**—powered by a Zero-Cost Serverless RAG architecture on AWS Lambda, API Gateway, and Gemini LLM. "
        "I'm here to answer questions about Amol's cloud engineering skills, projects, and hiring availability!"
    ),
    "resume": (
        "You can download Amol Raut's latest ATS-optimized resume directly using the **Resume / CV** button on this portfolio website. "
        "For security, it generates a time-limited **AWS S3 Pre-Signed URL (valid for 48 hours)** and emails it to you via Amazon SES."
    ),
    "notice": (
        "Amol Raut is an **Immediate Joiner** (0 days notice period) and is available to join right away for remote, hybrid, or onsite roles."
    ),
    "location": (
        "Amol Raut is currently based in **Nagpur, Maharashtra, India**, and is open to **Remote, Hybrid, or Relocation** (Pune, Bengaluru, Hyderabad, Mumbai)."
    ),
    "ctc": (
        "Amol's expected compensation is **10 – 12 LPA** (open to discussion based on role and cloud/DevOps responsibilities). He is an immediate joiner."
    ),
}

def build_all_projects_overview() -> str:
    """Builds a clean, structured list of all projects directly from knowledge_base.json."""
    lines = ["Here is an overview of **Amol Raut's Cloud, DevOps & GenAI Projects**:\n"]
    for c in KNOWLEDGE_BASE:
        cid = c.get("id", "").lower()
        if "flagship" in cid or "project_" in cid:
            lines.append(f"• **{c['category']}**")
    lines.append(
        "\nAsk me about any specific project number or technology (e.g., *Project 01*, *Terraform Project 04*, or *RDS Project 07*) for full architecture details!"
    )
    return "\n".join(lines)


def check_fast_track(question: str):
    q = re.sub(r"[^a-z0-9\s]", "", question.lower()).strip()
    words = q.split()
    meaningful_words = [w for w in words if w not in STOP_WORDS]

    if q in ["hi", "hello", "hey", "hii", "helo", "good morning", "good afternoon", "good evening"]:
        return FAST_TRACK_QA["greeting"]

    if any(phrase in q for phrase in ["who are you", "are you a bot", "are you human", "are you ai", "bot or"]):
        return FAST_TRACK_QA["identity"]

    # Catch general project overview queries like "projects" or "tell me about your projects"
    if meaningful_words in [["project"], ["projects"], ["all", "projects"], ["all", "project"], ["work"], ["works"]]:
        return build_all_projects_overview()

    if len(words) <= 7:
        if any(w in words for w in ["resume", "cv", "biodata"]):
            return FAST_TRACK_QA["resume"]
        if any(w in words for w in ["notice", "join", "joining"]):
            return FAST_TRACK_QA["notice"]
        if any(w in words for w in ["location", "city", "where", "live", "based"]):
            return FAST_TRACK_QA["location"]
        if any(w in words for w in ["ctc", "ectc", "salary", "package", "compensation"]):
            return FAST_TRACK_QA["ctc"]
    return None


def retrieve_relevant_chunks(question: str, top_k: int = 4) -> list:
    q_lower = question.lower()
    raw_words = re.findall(r"\b[a-z0-9\-\.]+\b", q_lower)
    words = {w for w in raw_words if len(w) >= 3 and w not in STOP_WORDS}
    for short_term in ["s3", "ec2", "ad", "cv", "hr", "ui", "os", "v1", "v2", "ai"]:
        if short_term in raw_words:
            words.add(short_term)

    if not words:
        return []

    scored_chunks = []
    is_general_or_latest = any(
        term in words
        for term in ["latest", "advance", "advanced", "new", "flagship", "all", "projects", "project", "best", "recent", "v2"]
    )

    for chunk in KNOWLEDGE_BASE:
        score = 0
        chunk_id = chunk.get("id", "").lower()
        keywords = [kw.lower() for kw in chunk.get("keywords", [])]
        kw_tokens = set(re.findall(r"\b[a-z0-9\-\.]+\b", " ".join(keywords)))
        category_tokens = set(re.findall(r"\b[a-z0-9\-\.]+\b", chunk.get("category", "").lower()))
        content_tokens = set(re.findall(r"\b[a-z0-9\-\.]+\b", chunk.get("content", "").lower()))

        for word in words:
            if word in kw_tokens:
                score += 4
            elif word in category_tokens:
                score += 3
            elif word in content_tokens:
                score += 1

        if score >= 3 and is_general_or_latest and ("flagship" in chunk_id or "project_01" in chunk_id):
            score += 6

        if score >= 3:
            scored_chunks.append((score, chunk))

    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored_chunks[:top_k]]


def build_local_rag_fallback(question: str, relevant_chunks: list) -> str:
    if not relevant_chunks:
        return OUT_OF_SCOPE_REPLY

    q_lower = question.lower()
    if any(w in q_lower for w in ["all projects", "list projects", "projects"]):
        return build_all_projects_overview()

    top_chunk = relevant_chunks[0]
    response_parts = [f"**{top_chunk['category']}**\n{top_chunk['content']}"]
    if len(relevant_chunks) > 1 and any(w in q_lower for w in ["detail", "explain", "more", "architecture", "skills"]):
        second = relevant_chunks[1]
        response_parts.append(f"\n**Related Highlight — {second['category']}:**\n{second['content']}")
    return "\n".join(response_parts)


def call_gemini_model(prompt_text: str, model_name: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_name}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 1200,
        },
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=12) as response:
        result = json.loads(response.read().decode("utf-8"))
        return result["candidates"][0]["content"]["parts"][0]["text"].strip()


def lambda_handler(event, context):
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "OPTIONS,POST",
    }

    http_method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod", "")
    )
    if http_method == "OPTIONS":
        return {"statusCode": 200, "headers": headers, "body": ""}

    try:
        body = (
            json.loads(event.get("body", "{}"))
            if isinstance(event.get("body"), str)
            else event
        )
        question = body.get("question", "").strip()

        if not question:
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": "Please provide a valid question."}),
            }

        fast_answer = check_fast_track(question)
        if fast_answer:
            return {
                "statusCode": 200,
                "headers": headers,
                "body": json.dumps({"answer": fast_answer, "version": "v2.1-canary-auto"}),
            }

        relevant_chunks = retrieve_relevant_chunks(question, top_k=4)

        if not relevant_chunks:
            return {
                "statusCode": 200,
                "headers": headers,
                "body": json.dumps(
                    {
                        "answer": OUT_OF_SCOPE_REPLY,
                        "version": "v2.1-canary-auto",
                    }
                ),
            }

        context_text = "\n\n".join(
            [f"[{c['category']}]\n{c['content']}" for c in relevant_chunks]
        )
        all_categories = "\n".join([f"- {c['category']}" for c in KNOWLEDGE_BASE])

        system_prompt = f"""You are Amol Raut's official AI Portfolio Assistant (v2.0 Serverless GenAI RAG).
Answer the recruiter or visitor's question completely, clearly, and professionally using ONLY the Verified Context below.

STRICT RULES:
1. Never invent, guess, or assume facts outside the Verified Context.
2. Always finish all sentences and bullet points cleanly—never cut off mid-sentence.
3. If asked for "all projects" or an overview, list the project titles from the Complete Portfolio Index and highlight the Latest Flagship v2.0 GenAI RAG Upgrade and Project 01 first.
4. If the answer is not in the context or the question is off-topic, reply ONLY with: "{OUT_OF_SCOPE_REPLY}"
5. Never use technical phrases like "Verified Context", "JSON", or "knowledge base" in your response.

COMPLETE PORTFOLIO INDEX:
{all_categories}

DETAILED VERIFIED CONTEXT:
{context_text}

USER QUESTION:
{question}
"""

        answer = None
        for model in MODELS_CASCADE:
            if not GEMINI_API_KEY:
                break
            try:
                answer = call_gemini_model(system_prompt, model)
                break
            except Exception as e:
                print(f"Model {model} skipped: {str(e)}")
                continue

        if not answer:
            answer = build_local_rag_fallback(question, relevant_chunks)

            

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"answer": answer, "version": "v2.1-canary-auto"}),
        }

    except Exception as e:
        print(f"Lambda Execution Error: {str(e)}")
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps(
                {"error": "Internal server error while processing your request."}
            ),
        }
