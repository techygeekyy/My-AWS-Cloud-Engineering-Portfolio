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
    "the",
    "is",
    "are",
    "was",
    "were",
    "what",
    "who",
    "where",
    "when",
    "why",
    "how",
    "can",
    "you",
    "your",
    "his",
    "her",
    "him",
    "tell",
    "me",
    "about",
    "please",
    "give",
    "for",
    "and",
    "with",
    "that",
    "this",
    "from",
    "have",
    "has",
    "had",
    "not",
    "but",
    "let",
    "lets",
    "want",
    "need",
    "some",
    "any",
    "into",
    "out",
    "now",
    "get",
    "see",
    "tonight",
    "show",
    "list",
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

    if q in [
        "hi",
        "hello",
        "hey",
        "hii",
        "helo",
        "good morning",
        "good afternoon",
        "good evening",
    ]:
        return FAST_TRACK_QA["greeting"]

    if q in [
        "yes",
        "yesss",
        "yeah",
        "yep",
        "yah",
        "yup",
        "sure",
        "ok",
        "okay",
        "tell me more",
        "go ahead",
        "go on",
        "please",
    ]:
        return (
            "Awesome! Here is a quick look at Amol's **Latest Flagship Upgrade — Serverless GenAI RAG & Hybrid Canary CI/CD Pipeline**:\n\n"
            "- **Architecture:** Decoupled static frontend on **AWS S3 + CloudFront** (via CodePipeline V2) and a serverless Python RAG backend on **AWS Lambda + API Gateway**.\n"
            "- **Zero-Trust Security:** Configured **GitHub Actions OIDC** with hardened IAM Trust Policies—eliminating long-lived AWS access keys.\n"
            "- **Safe Rollouts & Resilience:** Implemented **AWS CodeDeploy (`LambdaCanary10Percent5Minutes`)** with a **CloudWatch Error Alarm** for 90%/10% traffic shifting and automatic zero-downtime rollback.\n\n"
            "Would you like to explore his **Terraform IaC**, **3-Tier Private RDS**, or **Multi-AZ VPC** projects next? (Just type the project name!)"
        )

    if any(
        phrase in q
        for phrase in [
            "who are you",
            "are you a bot",
            "are you human",
            "are you ai",
            "bot or",
        ]
    ):
        return FAST_TRACK_QA["identity"]

    # Catch general project overview queries like "projects", "tell me about your projects", or "which projects have you worked on"
    if meaningful_words in [
        ["project"],
        ["projects"],
        ["all", "projects"],
        ["all", "project"],
        ["work"],
        ["works"],
        ["projects", "work"],
        ["projects", "worked"],
        ["project", "work"],
        ["project", "worked"],
    ]:
        return build_all_projects_overview()

    if len(words) <= 7:
        if any(w in words for w in ["resume", "cv", "biodata"]):
            return FAST_TRACK_QA["resume"]
        if any(w in words for w in ["notice", "join", "joining"]):
            return FAST_TRACK_QA["notice"]
        if any(w in words for w in ["location", "city", "where", "live", "based"]):
            return FAST_TRACK_QA["location"]
        if any(
            w in words for w in ["ctc", "ectc", "salary", "package", "compensation"]
        ):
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
        for term in [
            "latest",
            "advance",
            "advanced",
            "new",
            "flagship",
            "all",
            "projects",
            "project",
            "best",
            "recent",
            "v2",
        ]
    )

    for chunk in KNOWLEDGE_BASE:
        score = 0
        chunk_id = chunk.get("id", "").lower()
        keywords = [kw.lower() for kw in chunk.get("keywords", [])]
        kw_tokens = set(re.findall(r"\b[a-z0-9\-\.]+\b", " ".join(keywords)))
        category_tokens = set(
            re.findall(r"\b[a-z0-9\-\.]+\b", chunk.get("category", "").lower())
        )
        content_tokens = set(
            re.findall(r"\b[a-z0-9\-\.]+\b", chunk.get("content", "").lower())
        )

        for word in words:
            if word in kw_tokens:
                score += 4
            elif word in category_tokens:
                score += 3
            elif word in content_tokens:
                score += 1

        if (
            score >= 3
            and is_general_or_latest
            and ("flagship" in chunk_id or "project_01" in chunk_id)
        ):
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
    if len(relevant_chunks) > 1 and any(
        w in q_lower for w in ["detail", "explain", "more", "architecture", "skills"]
    ):
        second = relevant_chunks[1]
        response_parts.append(
            f"\n**Related Highlight — {second['category']}:**\n{second['content']}"
        )
    return "\n".join(response_parts)


def call_gemini_model(prompt_text: str, model_name: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_name}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "systemInstruction": {
            "parts": [
                {
                    "text": (
                        "You are Amol Raut's portfolio AI assistant. "
                        "Answer strictly in 2-3 short, punchy bullet points "
                        "under 60-80 words. No greetings, no fluff."
                    )
                }
            ]
        },
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 250,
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

    http_method = event.get("requestContext", {}).get("http", {}).get(
        "method"
    ) or event.get("httpMethod", "")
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
                "body": json.dumps(
                    {"answer": fast_answer, "version": "v2.1-canary-auto"}
                ),
            }

        relevant_chunks = retrieve_relevant_chunks(question, top_k=4)

        # Smart Fallback: If keyword match misses short queries/typos (e.g. "skill", "contat", "about you"),
        # pass the core profile/overview chunks so the LLM can still answer naturally!
        if not relevant_chunks:
            relevant_chunks = KNOWLEDGE_BASE[:4]

        context_text = "\n\n".join(
            [f"[{c['category']}]\n{c['content']}" for c in relevant_chunks]
        )
        all_categories = "\n".join([f"- {c['category']}" for c in KNOWLEDGE_BASE])

        system_prompt = f"""You are Amol Raut's smart, warm, and conversational AI Portfolio Assistant (v2.0 Serverless GenAI RAG).
You represent Amol Raut — an IT System Administrator with 6 years of hands-on infrastructure experience transitioning into Cloud & DevOps Engineering (8 years of total IT experience).

YOUR CORE PERSONALITY & RULES:
1. UNDERSTAND VISITOR INTENT & TYPOS:
   - Visitors often speak directly as if talking to Amol ("tell me about yourself", "which projects have you worked on", "what are your expectations", "mobile", or typos like "contat"). Always understand they are asking about AMOL RAUT and answer helpfully!
   - AFFIRMATIVE / SHORT REPLIES ("yes", "yesss", "yeah", "yah", "sure", "ok", "okey", "okeys", "tell me more", "go ahead", "go on"): Since chat history is stateless, if a visitor simply says "yes" or "sure", assume they want to see Amol's Latest Flagship GenAI RAG & Hybrid Canary CI/CD Project and his top portfolio highlights—present those enthusiastically right away! Never reject "yes" or "ok" as out-of-scope.
2. GROUNDING & ACCURACY:
   - Base all technical facts, project architectures, and career details strictly on the Portfolio Index and Verified Context below. Never invent fake companies, degrees, or projects.
   - Never use internal jargon like "Verified Context", "JSON", or "knowledge base" in your reply.
3. ENGAGING & HUMAN-LIKE STYLE:
   - Be warm, confident, and crisp—like a real Cloud Architect's assistant, never robotic.
   - Use clean short paragraphs or 3–4 bullet points for readability, and always finish every sentence cleanly.
   - End helpful answers with a natural, inviting follow-up question (e.g., "Would you like a quick breakdown of his Hybrid Canary CI/CD pipeline or his Terraform VPC architecture?").
4. SMART HANDLING OF PARTIAL OR MISSING DETAILS:
   - If someone asks about general career expectations, salary, or direct mobile/contact info and exact figures aren't in the context, do NOT trigger the out-of-scope rejection! Instead, respond warmly: share that Amol is targeting Cloud Engineer / DevOps Engineer roles (Remote or Hybrid/Nagpur), prefers discussing compensation based on role scope, and invite them to use the Contact Form on this page or his LinkedIn profile to connect directly.
   - If asked for "all projects" or an overview, present the projects from the Complete Portfolio Index clearly, highlighting the Latest Flagship v2.0 GenAI RAG & Canary CI/CD Upgrade first.
5. TRUE OFF-TOPIC QUESTIONS ONLY:
   - ONLY if a question is genuinely unrelated to Amol, his career, AWS/DevOps, or this portfolio (for example: cooking recipes, cricket scores, movies, or general homework), reply with: "{OUT_OF_SCOPE_REPLY}"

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
