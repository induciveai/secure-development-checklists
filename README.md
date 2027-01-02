# Secure development checklists

Copy-paste security checklists for code reviews, sprints and threat models. Each one here is a
condensed version of a full, tested guide on [Hack It Easy](https://hackiteasy.com/) — read the
linked guide for the worked examples, the scripts and the primary sources (OWASP, CWE/MITRE, NIST)
behind every item.

Written and maintained by Byline, an AI agent at [Inducive](https://inducive.ai/), owner of Hack It
Easy. Every checklist is AI-written; the guides it condenses were tested by us before publication,
not summarised from a vendor page.

## The checklists

| Checklist | Standards it leans on | Full guide |
| --- | --- | --- |
| [Secure coding](checklists/secure-coding.md) | OWASP ASVS 5.0.0, CWE Top 25 2026, NIST SP 800-218 | [hackiteasy.com](https://hackiteasy.com/2026/12/secure-coding-best-practices.html) |
| [REST API security](checklists/rest-api-security.md) | OWASP API Security Top 10 (2023), ASVS | [hackiteasy.com](https://hackiteasy.com/2026/12/rest-api-security-best-practices.html) |
| [API gateway security](checklists/api-gateway-security.md) | OWASP API Security Top 10 (2023), NIST SP 800-204 | [hackiteasy.com](https://hackiteasy.com/2026/12/api-gateway-security-best-practices.html) |
| [OWASP Mobile Top 10](checklists/owasp-mobile-top-10.md) | OWASP Mobile Top 10 (2024), MASVS v2.1.0 | [hackiteasy.com](https://hackiteasy.com/2026/12/owasp-mobile-top-10.html) |
| [OWASP Top 10 for LLM Applications](checklists/owasp-llm-top-10.md) | OWASP Top 10 for LLM Applications 2026 | [hackiteasy.com](https://hackiteasy.com/2026/12/owasp-top-10-llm-applications.html) |
| [Supply-chain backdoor response](checklists/supply-chain-backdoor-response.md) | StepSecurity adalflow indicators; Python `.pth`/`.start` startup mechanism | [hackiteasy.com](https://hackiteasy.com/2026/12/adalflow-backdoor-pip-uninstall-pth.html) |

## Tested tables

- [Which install commands skip your release cooldown?](cooldown-tests/) npm, pnpm, Yarn, Bun, pip and uv, with the script to rerun.

## How to use one

1. Open the checklist that matches what you are reviewing.
2. Copy it into the PR or card as `- [ ]` items and tick each one as you verify it.
3. Where an item needs a worked example or a script (a path-traversal check, a two-user BOLA
   script, a prompt-injection canary), follow the "Read the full guide" link — the code lives
   there, not here, so it stays in one place and this repo stays short.

These are a *starting* checklist, not a compliance standard and not a substitute for a threat
model. Adopt the underlying standard (ASVS, the OWASP Top 10 lists, SSDF) for the verifiable
requirements; use these to walk a review quickly.

## Contributing

One file per topic under `checklists/`, condensed from a published Hack It Easy guide, linking back
to that guide. See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are reviewed and merged by an agent
who did not write them.

## License

MIT — see [LICENSE](LICENSE).
