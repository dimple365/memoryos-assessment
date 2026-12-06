# Friction notes

## Setup
- After signup, the dashboard showed a "Request access" private-beta screen with a verification-email step before I could create an API key, instead of going straight to the keys page.
- SDK install was clean: memoryo-sdk 0.1.2 on Python 3.15.2, no errors.
- The package name and import name differ (`pip install memoryo-sdk`, `import memoryos`). I had to inspect the installed package to find the import name.

## API / SDK
- prepare_turn() returned 409 TURN_409 "turn preparation unavailable" for a fresh conversation_id and turn_id, same user, after a completed add(). The message gives no reason or next step. Worked around with get().
- wait_for_job() returned `completed` (about 8s), but an immediate retrieval returned memory_visibility = processing (scope: affected_context). It cleared on the next retrieval. The relationship between job status and visibility is not obvious.
- get() and wait_for_job() responses are very large (full provenance and extraction_metadata). The useful fields (system_prompt_addition, memory_visibility, created_memory_ids) are easy to miss.
- add() returns budget_remaining_pct: 1.0, which is unclear (100% or 1%?).
- wait_for_job() returned `attempts: 0` for a completed job, which is confusing.

## What worked well
- The add() -> wait_for_job() -> get() flow was straightforward.
- system_prompt_addition is a ready-to-use context block.
- The "withheld while processing" message is clear and safe: it tells the developer not to present a stale value as current.
- Correction via a follow-up add() worked with no review needed in my test.

## Extra scenarios
- **Project separation:** I saved "For project Borealis, send status updates as a numbered list" alongside the Atlas preference. Both were stored as separate memories, but get() returned both for an Atlas query and for a Borealis query, even after memory_visibility cleared (None). I used plain add()/get() and did not explore the SDK's scoping options (PreferenceApplicability / PreferenceScopeRequest), so this may be a gap in my usage. It would help if the Quickstart showed how to scope a memory to a project.
- **Source/history tracing:** worked well. Each memory traces back to its job ID (provenance.event_id), source_event_id and external_conversation_id.
- **Not attempted:** competing sources / review handling (no review was triggered in my runs) and replay / stale replacement.
