
import os
import time

from google import genai
from google.genai import types

from backend.retriever import retrieve_context
from backend.context_builder import build_context


MODEL_NAME = "gemini-3.5-flash"


SYSTEM_INSTRUCTION = """
You are a spoiler-free memory assistant for The Stormlight Archive.

Your job is to help readers remember information from the books.

STRICT RULES:

1. Answer ONLY using the context provided.
2. The context contains information available up to the reader's
   selected chapter.
3. Never use your general knowledge of the books.
4. Never reveal events, character developments, relationships,
   identities or information from beyond the provided context.
5. Do not speculate about future events.
6. If the answer cannot be established from the context,
   clearly say that the available information does not establish it.
7. You may connect information from different retrieved events,
   but every factual claim must be supported by the context.
8. Do not invent details to make an answer more complete.
9. Keep answers clear and conversational.
10. Start with the answer, do no say things like BASED ON PROVIDED CONTEXT

The reader's spoiler boundary must always be respected.
"""


client = genai.Client(
    api_key= os.environ["GEMINI_API_KEY"]
)


def ask_gemini(question, book, chapter_no):

    total_start = time.perf_counter()

    # 1. Retrieve relevant information
    start = time.perf_counter()

    retrieved = retrieve_context(
        question=question,
        book=book,
        chapter_no=chapter_no,
        series="stormlight",
        top_k=5
    )

    print(f"Retrieval: {time.perf_counter() - start:.2f}s")

    # 2. Build context
    start = time.perf_counter()

    context = build_context(retrieved)

    print(f"Context building: {time.perf_counter() - start:.2f}s")
    print(f"Context characters: {len(context):,}")

    # 3. Generate streaming response
    start = time.perf_counter()

    response_stream = client.models.generate_content_stream(
        model=MODEL_NAME,
        contents=f"""
READER'S READING POSITION:
Book: {book}
Chapter: {chapter_no}

RETRIEVED CONTEXT:
{context}

READER'S QUESTION:
{question}
""",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.2
        )
    )

    answer_parts = []

    print("\n--- SPAN REED RESPONSE ---\n")

    for chunk in response_stream:
        if chunk.text:
            print(chunk.text, end="", flush=True)
            answer_parts.append(chunk.text)

    print("\n")

    print(f"Gemini generation: {time.perf_counter() - start:.2f}s")
    print(f"Total: {time.perf_counter() - total_start:.2f}s")

    return "".join(answer_parts)
