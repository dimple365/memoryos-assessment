# MemoryOS Assessment: Atlas mini-agent

Mock-responder agent using the MemoryOS Python SDK: write, retrieve-before-generate, correction, fallback. Synthetic user: `atlas_test_user_01`.

## Versions
- Python 3.15.2
- memoryo-sdk 0.1.2 (import name: `memoryos`)
- python-dotenv

## Setup
```
python3 -m venv venv && source venv/bin/activate
pip install memoryo-sdk python-dotenv
cp env.example .env    # then fill in the key
```

Env vars: `MEMORYOS_API_KEY`, `MEMORYOS_BASE_URL` (values omitted)

## Run in order
```
python agent.py 1   # connect
python agent.py 2   # save preference, wait for job
python agent.py 3   # fresh-session recall
python agent.py 4   # correction via follow-up add()
python agent.py 5   # fallback + memory_visibility check
```

## Results
| Task | Status | Notes / log |
|---|---|---|
| 1 | Pass | logs_task1.log |
| 2 | Pass | Job completed in about 8s, 1 memory created. logs_task2.log |
| 3 | Pass | Retrieved with get(). prepare_turn() returned 409 TURN_409 "turn preparation unavailable" and was not resolved. logs_task3.log |
| 4 | Pass | Path: follow-up update via add(). No review was triggered. Right after the job completed, retrieval returned memory_visibility=processing (handled by the pre-LLM check, see logs_task4.log). Re-retrieval returned only the new preference (logs_task4_retry.log). |
| 5 | Pass | Live call plus a SIMULATED timeout (labelled in output). logs_task5.log |

## Notes
- Responder is a mock; it formats output from the retrieved preference text.
- Blocking on wait_for_job is for the verification test only. In production, reply first and write memory in the background, because extraction is an async LLM job.
- Synthetic data only. No secrets in this repo.
- AI tool used: Claude.

## Extra scenarios (extra_tests.py)
| Scenario | Status | Notes / log |
|---|---|---|
| Source/history tracing | Pass | Each memory traces back to its job ID (provenance.event_id), source_event_id and external_conversation_id. logs_extra_tracing.log |
| Project separation | Fail | I saved a second preference for project Borealis ("numbered list"). Both memories were stored as separate items, but get() returned BOTH for an Atlas query and for a Borealis query, even after memory_visibility cleared (None). I used plain add()/get() and did not explore the SDK's scoping options (e.g. PreferenceApplicability / PreferenceScopeRequest), so this may be a gap in my usage rather than the product. logs_extra_separation.log, logs_extra_separation_retry.log |
| Competing sources and review handling | Not attempted | No review or clarification was triggered in my runs. |
| Replay or stale replacement | Not attempted | Out of the time I had. |
