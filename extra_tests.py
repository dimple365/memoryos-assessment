import os, sys
from dotenv import load_dotenv
from memoryos import Memory

load_dotenv(".env")
USER = "atlas_test_user_01"
mem = Memory(api_key=os.environ["MEMORYOS_API_KEY"])

def show(label, q):
    res = mem.get(q, external_user_id=USER)
    print(f"\n--- {label} | query: {q} ---")
    print("memory_visibility:", res.memory_visibility)
    for i in res.items:
        print("-", i.content)

def separation():
    r = mem.add(messages=[{"role": "user",
                           "content": "For project Borealis, send status updates as a numbered list."}],
                external_user_id=USER, conversation_id="conv-borealis-01")
    print("job_id:", r.job_id)
    print("job status:", mem.wait_for_job(r.job_id, timeout=120).status)
    show("Atlas", "Project Atlas status update format")
    show("Borealis", "Project Borealis status update format")

def tracing():
    res = mem.get("Project Atlas status update format", external_user_id=USER)
    for i in res.items:
        d = i.model_dump()
        p = d.get("provenance") or {}
        print("memory_id:", d["id"])
        print("content:", d["content"])
        print("source_event_id:", d.get("source_event_id"))
        print("provenance.event_id (job id):", p.get("event_id"))
        print("external_conversation_id:", p.get("external_conversation_id"))
        print()

if __name__ == "__main__":
    {"separation": separation, "tracing": tracing}[sys.argv[1]]()