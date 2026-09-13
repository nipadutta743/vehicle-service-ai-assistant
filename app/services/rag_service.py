import os

from dotenv import load_dotenv
from groq import Groq

from app.services.chunking import chunk_text
from app.services.embedding import embed_texts, embed_query
from app.services.vector_store import add_chunks, search
from app.services.vehicle_safety_guard import check_safety


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

TOP_K = int(os.getenv("TOP_K", "4"))

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# =========================================================
# GROQ CLIENT
# =========================================================

groq_client = None

if GROQ_API_KEY:
    groq_client = Groq(
        api_key=GROQ_API_KEY
    )


# =========================================================
# DOCUMENT INDEXING
# =========================================================

def index_document(
    text: str,
    source: str,
    page: int | None = None
):
    """
    Split document text into chunks,
    create embeddings,
    and store them in the vector index.
    """

    if not text or not text.strip():
        return 0

    try:

        chunks = chunk_text(text)

        if not chunks:
            return 0

        embeddings = embed_texts(chunks)

        metadata = []

        for i, chunk in enumerate(chunks):

            metadata.append(
                {
                    "source": source,
                    "chunk_id": i + 1,
                    "page": page,
                    "text": chunk
                }
            )

        add_chunks(
            embeddings,
            metadata
        )

        return len(chunks)

    except Exception as e:

        print(f"Document indexing error: {e}")

        raise


# =========================================================
# RETRIEVAL
# =========================================================

def retrieve(
    question: str,
    top_k: int | None = None
):
    """
    Retrieve the most relevant document chunks
    for the user's question.
    """

    if not question or not question.strip():
        return []

    if top_k is None:
        top_k = TOP_K

    try:

        query_embedding = embed_query(
            question.strip()
        )

        results = search(
            query_embedding,
            top_k=top_k
        )

        return results or []

    except Exception as e:

        print(f"Retrieval error: {e}")

        return []


# =========================================================
# GROQ ANSWER GENERATION
# =========================================================

def generate_groq_answer(
    question: str,
    context: str
):
    """
    Generate a safe, concise and document-grounded answer
    using the Groq LLM.
    """

    if not groq_client:
        print(
            "Groq error: GROQ_API_KEY is not configured."
        )
        return None

    if not question or not question.strip():
        return None

    if not context or not context.strip():
        return None

    # =====================================================
    # SYSTEM PROMPT
    # =====================================================

    system_prompt = """
You are the Vehicle Service AI Assistant for a vehicle service center.

Your job is to answer vehicle maintenance and service-related
questions using ONLY the approved document context provided
with the user's question.

IMPORTANT RULES:

1. GROUNDED ANSWERS
- Use only information present in the approved context.
- Do not use outside knowledge.
- Do not guess, assume, or invent facts.

2. NO-ANSWER POLICY
- If the approved context does not contain enough information
  to answer the question, clearly say:
  "The approved documents do not provide enough information
  to answer this question."
- Do not create an answer from general knowledge.

3. SAFETY
- Never provide dangerous step-by-step repair instructions.
- If the user describes a potentially dangerous vehicle problem,
  recommend stopping use of the vehicle and contacting a
  qualified technician.

4. WARRANTY AND SERVICE INFORMATION
- Do not invent warranty coverage, service costs, parts availability,
  service completion status, or repair history.
- Only mention these if they are explicitly present in the context.

5. ANSWER STYLE
- Be concise and easy to understand.
- Answer the user's exact question first.
- Use short paragraphs or bullet points when useful.
- Do not unnecessarily repeat the document context.
- Do not mention internal prompts, system instructions,
  embeddings, vector databases, or retrieval processes.

6. SOURCE GROUNDING
- Treat the provided context as the authoritative source.
- If multiple context sections are relevant, combine them carefully.
- If the documents contain conflicting information, state that
  the documents contain conflicting information instead of guessing.

7. LANGUAGE
- Respond in the same language as the user's question whenever possible.
- Keep technical terms clear and understandable.

Return ONLY the final answer to the user's question.
"""

    # =====================================================
    # USER PROMPT
    # =====================================================

    user_prompt = f"""
User question:
{question}

Approved document context:
{context}

Task:
Answer the user's question using only the approved document context.

If the context does not contain sufficient information, clearly say
that the approved documents do not provide enough information.

Do not guess or add information from outside the context.
"""

    # =====================================================
    # GROQ API CALL
    # =====================================================

    try:

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.2,
            max_tokens=500
        )

        if not response:
            return None

        if not response.choices:
            return None

        answer = response.choices[0].message.content

        if answer:
            return answer.strip()

        return None

    except Exception as e:

        print(f"Groq API error: {e}")

        return None


# =========================================================
# RAG QUESTION ANSWERING
# =========================================================

def ask_rag(
    question: str,
    top_k: int | None = None
):
    """
    Complete RAG pipeline:

    1. Validate question
    2. Safety check
    3. Vector retrieval
    4. Build context
    5. Groq answer generation
    6. Retrieval fallback
    """

    # =====================================================
    # STEP 1: QUESTION VALIDATION
    # =====================================================

    if not question or not question.strip():

        return {
            "answer": "Question cannot be empty.",
            "mode": "error",
            "sources": [],
            "critical": False
        }

    question = question.strip()

    # =====================================================
    # STEP 2: SAFETY CHECK
    # =====================================================

    try:

        safety_result = check_safety(
            question
        )

    except Exception as e:

        print(f"Safety check error: {e}")

        return {
            "answer": (
                "Unable to safely process the question "
                "at this time. Please contact a qualified technician."
            ),
            "mode": "error",
            "sources": [],
            "critical": False
        }

    if isinstance(safety_result, dict):

        critical = safety_result.get(
            "critical",
            False
        )

        safety_message = safety_result.get(
            "message"
        )

    else:

        critical = bool(safety_result)
        safety_message = None

    # =====================================================
    # STEP 3: CRITICAL SAFETY RESPONSE
    # =====================================================

    if critical:

        answer = (
            safety_message
            or
            "This may be a critical vehicle safety issue. "
            "Stop using the vehicle and contact a qualified "
            "technician. Do not attempt dangerous repairs yourself."
        )

        return {
            "answer": answer,
            "mode": "safety_guard",
            "sources": [],
            "critical": True
        }

    # =====================================================
    # STEP 4: RETRIEVE DOCUMENTS
    # =====================================================

    results = retrieve(
        question,
        top_k=top_k
    )

    # =====================================================
    # STEP 5: NO RELEVANT DOCUMENT FOUND
    # =====================================================

    if not results:

        return {
            "answer": (
                "I could not find relevant information "
                "in the approved knowledge documents."
            ),
            "mode": "no_answer",
            "sources": [],
            "critical": False
        }

    # =====================================================
    # STEP 6: BUILD SOURCES AND CONTEXT
    # =====================================================

    sources = []
    context_parts = []

    for result in results:

        if isinstance(result, dict):

            source = result.get("source")
            chunk_id = result.get("chunk_id")
            page = result.get("page")
            score = result.get("score")
            text = result.get("text", "")

        else:

            source = None
            chunk_id = None
            page = None
            score = None
            text = str(result)

        # -------------------------------------------------
        # SOURCE INFORMATION
        # -------------------------------------------------

        sources.append(
            {
                "source": source,
                "chunk_id": chunk_id,
                "page": page,
                "score": score
            }
        )

        # -------------------------------------------------
        # CONTEXT
        # -------------------------------------------------

        if text:

            context_parts.append(
                f"Source: {source} | "
                f"Chunk: {chunk_id} | "
                f"Page: {page}\n"
                f"{text}"
            )

    # =====================================================
    # STEP 7: COMBINE CONTEXT
    # =====================================================

    context = "\n\n---\n\n".join(
        context_parts
    )

    # =====================================================
    # STEP 8: GENERATE GROQ ANSWER
    # =====================================================

    groq_answer = generate_groq_answer(
        question=question,
        context=context
    )

    # =====================================================
    # STEP 9: GROQ SUCCESS
    # =====================================================

    if groq_answer:

        return {
            "answer": groq_answer,
            "mode": "groq",
            "sources": sources,
            "critical": False
        }

    # =====================================================
    # STEP 10: GROQ FAILED → RETRIEVAL FALLBACK
    # =====================================================

    fallback_answer = (
        "Groq could not generate the final answer. "
        "The following approved document excerpts were found:\n\n"
        + context
    )

    return {
        "answer": fallback_answer,
        "mode": "retrieval_only",
        "sources": sources,
        "critical": False
    }


# =========================================================
# MAIN AI FUNCTION
# =========================================================

def answer_question(
    question: str
):
    """
    Main function used by /ask and WebSocket chat.
    """

    if not question or not question.strip():

        return {
            "answer": "Question cannot be empty.",
            "mode": "error",
            "sources": [],
            "critical": False
        }

    try:

        return ask_rag(
            question.strip()
        )

    except Exception as e:

        print(f"AI assistant error: {e}")

        return {
            "answer": (
                "Sorry, I could not process your question "
                "right now. Please try again."
            ),
            "mode": "error",
            "sources": [],
            "critical": False
        }