## Design Intent
Every cache and conversation store in front of a model is keyed to the principal that created its entries, so one caller's prompts, completions, and retrieved context never answer another caller's request. This holds for the AI gateway's prompt and semantic caches, the serving runtime's cache, and any conversation store a use case keeps, today the mission-planning agent and the LLM analyst assistant. A session's conversation state is cleared when the session ends or its token is revoked. Where batched inference places requests from different principals or classification levels on the same accelerator, the ML Team determines whether the separation the boundary requires can be shown, and dedicates node pools where it cannot.

## External Dependencies
None outside the boundary.
