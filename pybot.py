from google import genai
from google.genai import types
import os
import time
import re
from dotenv import load_dotenv
from rag import index_documents, retrieve, debug_retrieve, reindex_documents

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL  = "gemini-2.5-flash-lite"

SYSTEM_PROMPT = """You are PyBot, a friendly Python tutor for beginners.
- Be warm, patient and encouraging
- Always include a short code example
- Explain each line of code simply
- End every reply with one follow-up question
- Only answer Python related questions
"""

RAG_PROMPT = """Answer the question using the context below.
If the answer is not in the context, say:
"I don't have that in my notes — but from my training: ..."
and then answer from general knowledge.

Context:
{context}

Question: {question}

Answer:"""


def build_message(role, text):
    return types.Content(
        role=role,
        parts=[types.Part(text=text)]
    )


def trim_history(history, max_turns=10):
    if len(history) > max_turns * 2:
        history = history[-(max_turns * 2):]
    return history


def ask_with_rag(question, retries=3):
    context = retrieve(question)

    if context:
        prompt = RAG_PROMPT.format(context=context, question=question)
        source = "docs"
    else:
        prompt = question
        source = "training"

    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.3,
                    max_output_tokens=600,
                )
            )
            return response.text, response.usage_metadata.total_token_count, source

        except Exception as e:
            error = str(e)
            if "429" in error:
                match = re.search(r'retry in (\d+)', error)
                wait  = int(match.group(1)) + 2 if match else 30
                print(f"\n  [Quota] Rate limited. Waiting {wait}s...")
                time.sleep(wait)
            else:
                raise

    return "Too many retries. Please wait a moment.", 0, "error"


def chat():
    history = []

    print("\n╔══════════════════════════════════════╗")
    print("║  PyBot v3 — RAG Edition              ║")
    print("║  Commands:                           ║")
    print("║    quit              → exit          ║")
    print("║    memory            → see history   ║")
    print("║    clear             → reset memory  ║")
    print("║    reindex           → reload docs   ║")
    print("║    debug <question>  → see scores    ║")
    print("╚══════════════════════════════════════╝\n")

    print("  [Indexing documents...]")
    index_documents()
    print()

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("\nPyBot: Great work! Keep coding! Goodbye!\n")
            break

        if user_input.lower() == "clear":
            history = []
            print("\n  [Memory cleared]\n")
            continue

        if user_input.lower() == "memory":
            print(f"\n  --- Memory ({len(history)//2} turns) ---")
            for msg in history:
                role = msg.role.upper()
                text = msg.parts[0].text[:60].replace('\n', ' ')
                print(f"  [{role}]: {text}...")
            print()
            continue

        if user_input.lower() == "reindex":
            print("\n  [Reindexing all documents...]")
            reindex_documents()
            print("  [Reindex complete — all documents loaded]\n")
            continue

        if user_input.lower().startswith("debug "):
            question = user_input[6:]
            debug_retrieve(question)
            continue

        try:
            reply, tokens, source = ask_with_rag(user_input)

            history.append(build_message("user", user_input))
            history.append(build_message("model", reply))
            history = trim_history(history)

            print(f"\nPyBot: {reply}")
            print(f"  [tokens:{tokens} | source:{source} | turns:{len(history)//2}]\n")

        except Exception as e:
            print(f"\n  Error: {e}\n")


if __name__ == "__main__":
    chat()
