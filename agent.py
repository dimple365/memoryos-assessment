import os, sys, json, uuid
from importlib.metadata import version
from dotenv import load_dotenv
from memoryos import Memory

load_dotenv(".env")
USER = "atlas_test_user_01"
mem = Memory(api_key=os.environ["MEMORYOS_API_KEY"],
             base_url=os.getenv("MEMORYOS_BASE_URL", "https://api.memoryo.dev"))

def dump(label, obj):
    data = obj.model_dump() if hasattr(obj, "model_dump") else obj
    print(f"\n--- {label} ---\n{json.dumps(data, indent=2, default=str)}")
    return data

def new_id(p): return f"{p}-{uuid.uuid4().hex[:8]}"

def mock_reply(context):
    """MOCK responder: output format follows the retrieved preference."""
    c = context.lower()
    facts = ["Milestone 1 done", "API integration in progress", "Launch review Friday"]
    if "short paragraph" in c:
        return "Project Atlas: " + ", ".join(facts) + "."
    if "bullet" in c:
        return "Project Atlas status:\n" + "\n".join(f"- {f}" for f in facts)
    return "Project Atlas status: " + "; ".join(facts)

def task1():
    print("python", sys.version.split()[0], "| memoryo-sdk", version("memoryo-sdk"))
    dump("connect check (list)", mem.list(external_user_id=USER, limit=1))

def add_and_wait(text):
    r = mem.add(messages=[{"role": "user", "content": text}],
                external_user_id=USER, conversation_id=new_id("conv"))
    dump("add result", r)
    if r.job_id:
        # Blocking only for this verification test. In production never block a
        # live user turn: extraction is async, so write after replying and read later.
        dump("job status", mem.wait_for_job(r.job_id, timeout=120))
    return r

def task2():
    add_and_wait("For project Atlas, send status updates as bullet points.")

def handle_turn(user_msg, simulate=None):
    """Pre-LLM handler: fallback on failure, check memory_visibility BEFORE generating."""
    try:
        if simulate == "timeout":
            raise TimeoutError("SIMULATED timeout (not a live API result)")
        res = mem.get(user_msg, external_user_id=USER)
        print("\n--- retrieved context ---")
        print("retrieval_id:", res.retrieval_id)
        print("memory_visibility:", res.memory_visibility)
        print("system_prompt_addition:", res.system_prompt_addition)
        for i in res.items:
            print("item:", i.id, "|", i.content)
        vis = res.memory_visibility
        if vis is not None and vis.state in ("processing", "unavailable"):
            return f"[memory withheld: {vis.state}] Here is a general status update (no personalization)."
        if res.clarification_question:
            return f"[clarification needed] {res.clarification_question}"
        return mock_reply(res.system_prompt_addition)
    except Exception as e:
        print("ERROR:", type(e).__name__, e)
        return f"[FALLBACK: {type(e).__name__}] Here is a general status update (no personalization)."

def task3():
    print("\nREPLY:\n" + handle_turn("Give me a status update on Project Atlas"))

def task4():
    add_and_wait("Update: for project Atlas, use a short paragraph instead of bullet points.")
    reviews = mem.list_preference_reviews(USER)
    dump("pending preference reviews", reviews)
    for rv in reviews:  # resolve if a review was triggered
        print("Resolving review:", rv.question)
        dump("review answer", mem.answer_preference_review(
            rv.id, external_user_id=USER, version=rv.version, action="confirm"))
    print("\nREPLY after correction:\n" + handle_turn("Give me a status update on Project Atlas"))

def task5():
    print("LIVE:\n" + handle_turn("Status update on Project Atlas"))
    print("\nSIMULATED timeout:\n" + handle_turn("Status update on Project Atlas", simulate="timeout"))

if __name__ == "__main__":
    {"1": task1, "2": task2, "3": task3, "4": task4, "5": task5}[sys.argv[1]]()