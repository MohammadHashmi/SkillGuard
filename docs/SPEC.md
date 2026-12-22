# SkillGuard — Project specification
Version 0.1 | 2026-12-21 | Status: design baseline; implementation not started

## Objective
Build a static, evidence-backed security auditor for AI agent skills and, later, exported MCP tool metadata. Help developers identify risk before approving or deploying skills. Optimize for security depth, low false-positive rates, reproducible evaluation, and a demonstrable security engineering portfolio for Summer 2027 internships.

## Scope and requirements
| ID | Requirement |
|---|---|
| FR-01 | Scan a local skill directory (SKILL.md, metadata, relevant bundled scripts and dependencies). Add exported MCP tool definitions later; never contact servers to discover tools in this MVP. |
| FR-02 | Detect suspicious directives such as instruction hierarchy manipulation, concealment and approval bypass; begin with deterministic patterns and then add structural/contextual analysis. |
| FR-03 | Identify suspicious or excessive capabilities: filesystem, secrets, shell and network. Distinguish inferred capabilities from declared or actually enforced permissions. |
| FR-04 | Statically inspect bundled Python code with AST analysis and identify dangerous operations and supply-chain risks. Do not infer malicious intent from a single generic API call. |
| FR-05 | Correlate capabilities (private data access, external communication and untrusted influence) and explain contextual escalation. |
| FR-06 | Verify approved content using SHA-256 file inventory hashes in a JSON lockfile; detect additions, deletions and modifications. Require explicit reapproval; block mismatches by default, configurable. |
| FR-07 | Report stable rule IDs, severity, confidence, location, evidence, impact and remediation. Provide human-readable and JSON output first; add SARIF and GitHub code scanning before public release. |
| FR-08 | Expose configurable CI enforcement; High/Critical block by default. Explain default and stricter-policy false-blocking trade-offs. Distinguish scan failure from passing. |

## Architecture and technology
Python 3.12+, Typer CLI, Pydantic models, Python ast, safe YAML parsing, standard JSON, pytest, Ruff and static type checking. Use a src layout, small independently tested modules and a single make check entry point (document direct commands for Windows). GitHub Actions and self-scan demonstration later.

Local directory → skill loader → shared scan target and source locations → deterministic rules → contextual analysis/correlation → findings → scoring/policy → text/JSON/SARIF and CI. The MCP loader later normalizes compatible fields into the same model. The integrity verifier compares current inventory against protected approval records, independently of content detection. No speculative abstraction or full architecture scaffold before needed.

## Enforcement and evaluation
Severity (potential impact) and confidence (strength of evidence) are separate. Initially aggregate by maximum severity; add explicit contextual escalation once individual rules work. Interpret contextual evidence, including code blocks, without blanket exemptions. Default policy favors reducing false positives while monitoring recall; user-configurable enforcement governs blocking, not intrinsic detector performance.

Use 30–50 synthetic regression fixtures, a moderate real-world development corpus with seeded randomized development/validation splits, plus a separate untouched external benchmark for the final frozen release. Report precision, recall, FPR, F1, counts, category results where labels permit, false-blocking and scan latency. Deduplicate and disclose random-split leakage limitations. See PROJECT_STATUS.md for provisional sizes and dataset decisions.

## Non-goals and success
No runtime interception, automatic remote downloads, live untrusted MCP connections, execution of scanned code, or web UI. Optional LLM second opinion deferred and never the sole detector. Ship a documented public repository with tests, reproducible evidence, CI and a demo. The owner must be able to explain the design, code and limitations. No unmeasured achievements or guarantee of safety.
