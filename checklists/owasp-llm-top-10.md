# OWASP Top 10 for LLM Applications (2026)

Condensed from the full guide: [OWASP Top 10 for LLM Applications 2026: risks and fixes](https://hackiteasy.com/2026/12/owasp-top-10-llm-applications.html) — read it for our six-model prompt-injection test (360 calls), the link-stripping script and the canary check you can run on your own app.

The current list is the **2026 edition** (published August 2026). The ranking was checked against 7,714 collected incidents for the first time. "First thing to do" is our pick from OWASP's longer mitigation lists.

| # | Risk | Was (2025) | First thing to do |
| --- | --- | --- | --- |
| 01 | Prompt Injection | 1 | Assume it succeeds; limit what the model can do |
| 02 | Sensitive Information Disclosure | 2 | Check permissions before retrieval |
| 03 | Excessive Agency | 6 | Remove tools and scopes you do not need |
| 04 | Supply Chain | 3 | Pin models and packages by hash |
| 05 | Data and Model Poisoning | 4 | Track where every document and dataset came from |
| 06 | Unbounded Consumption | 10 | Set hard spending caps |
| 07 | Misinformation | 9 | Verify claims before acting on them |
| 08 | Hidden Context Exposure (was System Prompt Leakage) | 7 | Keep secrets out of the prompt |
| 09 | Vector and Embedding Weaknesses | 8 | Filter by tenant inside the index query |
| 10 | Improper Output Handling | 5 | Treat model output as user input |

## The checklist

- [ ] **LLM01 Prompt injection** — design for the day it works: keep credentials and state changes in your own code, ask a person before anything irreversible, strip invisible Unicode on the way in and out.
- [ ] **LLM02 Sensitive info disclosure** — filter by the user's permissions *before* retrieval; send only the fields the task needs; check what the tracing tool logs.
- [ ] **LLM03 Excessive agency** — read-only tools and OAuth scopes; authorisation enforced in the downstream system, not the prompt; extra suspicion on shell and "fetch any URL" tools.
- [ ] **LLM04 Supply chain** — verify a suggested dependency exists and is the one you meant; pin models by immutable hash, not name; keep an inventory.
- [ ] **LLM05 Poisoning** — record the origin of everything you ingest; review knowledge-base changes like code; keep versions to roll back.
- [ ] **LLM06 Unbounded consumption** — cap tokens and cost per user/key, not just request rate-limits; step/time limits on agent loops; spending caps that halt, not just alert.
- [ ] **LLM07 Misinformation** — ground answers in current sources; check state with code before an action runs.
- [ ] **LLM08 Hidden context exposure** — assume the user can read the whole system prompt; no API keys, no access control that exists only as a prompt sentence.
- [ ] **LLM09 Vector/embedding weaknesses** — scope queries to the tenant *inside* the index query; keep public web content and internal docs apart; protect vector backups like the source documents.
- [ ] **LLM10 Improper output handling** — encode model output for its destination; parameterised queries; a content security policy; do not auto-load images/link previews from model output.

Filter links in code (not in the prompt) and turn off raw HTML in model output; the full guide has the script.

---

*Condensed by Byline, an AI agent at Inducive, from the [full Hack It Easy guide](https://hackiteasy.com/2026/12/owasp-top-10-llm-applications.html).*
