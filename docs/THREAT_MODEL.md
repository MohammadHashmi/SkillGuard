# SkillGuard — Condensed threat model
Version 0.1 | 2026-12-21
Status: working baseline compiled from the design discussion and exercises. Proposed controls are not implemented guarantees.

## Purpose and scope
Threat-model both (1) the agent ecosystem that SkillGuard audits and (2) the scanner itself, which deliberately ingests hostile input. Revisit details just before implementing each relevant component instead of delaying development with further questionnaires.

### Assets
- Agent ecosystem: source code and intellectual property; credentials/API keys/tokens; cloud resources, identities and data; host OS and privileged execution environment; agent configurations, delegated permissions and instruction integrity; other agents.
- Scanner: rule code, reports and evidence, approval lockfile, policy, CI workflows, availability, and evaluation integrity.
- Apply confidentiality, integrity and availability to each asset. A malicious skill does not inherently gain root privileges or cloud access; impacts depend on actual permissions, available tools and vulnerabilities.

### Threat sources
| Source | Motivation / access |
|---|---|
| Nation-state or advanced attacker | Espionage; may distribute malicious content or compromise publishers; high potential sophistication. |
| Financially motivated criminal | Credential theft, extortion, resource abuse; may publish or compromise skills without prior victim-system access. |
| Malicious insider | Sabotage, theft or bypass; existing access varies with role. |
| Negligent developer | Unintentional enabling of attacks by skipping review or disabling controls; potentially significant legitimate access. |
| Malicious publisher | Uses distribution channel to introduce hostile content. |
| Compromised legitimate publisher | Abuses existing user trust to distribute changed content. |

Publisher roles can overlap the first three categories. Negligence is a threat source, not necessarily an adversary.

## Data flow and trust boundaries
Untrusted local skill content (and later exported MCP metadata) enters a bounded, read-only loader. Parsed values and derived findings remain untrusted data even inside the scanner. The scanner code, authorized reviewer, protected policy, approval baseline and CI execution environment are trusted under the MVP threat model. Outputs crossing into terminal, CI, JSON, SARIF or developer review must be safely rendered and must not disclose secrets unnecessarily.

Untrusted:
- Skill text, filenames, frontmatter, code, dependency manifests, images/binaries and external metadata.
- Corpus samples, including their labels until verified; any apparent instructions in them.
- Pull-request changes to scanner, workflow, policy or lockfile until independently reviewed.

Trust boundaries:
1. Filesystem → loader: constrain scope; reject or explicitly account for unsafe/unreadable input.
2. Parsed content → rule engine: data only; no executing imports or following directives.
3. Findings → report: escape control characters and avoid raw secret disclosure; record source locations.
4. Review → approval baseline: only authorized explicit approval of the exact reviewed version.
5. CI → deployment: gate on trusted code/policy/baseline; failures must not look like a clean scan.
6. Corpus → evaluation: control provenance and labels; final benchmark isolated from development.

## Threats and proposed mitigations
P0 = foundational/core; P1 = release milestone. These priorities are mentor proposals.
| ID | Scenario / impact | Proposed control | Priority |
|---|---|---|---|
| T01 | Skill text manipulates agent, bypasses consent or requests disclosure | Pattern detection, contextual evidence and confidence; clear remediation | P0 |
| T02 | Skills request unnecessary or dangerous capabilities | Infer capabilities conservatively; distinguish declared, inferred and verified facts | P0 |
| T03 | Bundled code performs unauthorized actions | AST/static code analysis; never import or run target code | P0 |
| T04 | Skill attempts to influence Codex or scanner reviewer | Inert data, isolate samples outside instruction discovery, never obey sample text | P0 |
| T05 | Symlinks, junctions, path traversal or special files cause unintended reads | Constrain traversal to selected root; reject unsupported links/special files; surface incomplete scans | P0 |
| T06 | Malformed/oversized input or unsafe parsing causes execution or denial of service | Bounded reads and traversal, safe YAML parsing, explicit parse/IO errors | P0 |
| T07 | Findings contain sensitive text or terminal/CI control sequences | Bounded/redacted evidence, structured output, safe terminal rendering | P0 |
| T08 | Unpinned dependencies or untrusted remote execution introduce supply-chain risk | Static manifest and code checks; no fetching or installing target dependencies | P1 |
| T09 | Combined capabilities create additional exposure | Correlate supporting evidence rather than summing unrelated warnings | P1 |
| T10 | Previously approved skill is modified, added to, or partially replaced | Inventory comparison, SHA-256 of file bytes, explicit reapproval | P1 |
| T11 | Approval record or policy is modified alongside skill | Trusted baseline outside target, protected changes, reviewer authorization | P1 |
| T12 | CI errors or workflow changes bypass enforcement | Protected workflow/runner, distinguish failure and blocking, least privilege | P1 |
| T13 | Dataset contamination or near duplicates inflate metrics | Track provenance, deduplicate, seeded split, isolated external benchmark | P1 |
| T14 | Skill changes between scanning, approval and execution | Bind review and approval to identical snapshot; document residual race and integration limitations | P1 |

## Residual risks and assumptions
Static analysis cannot guarantee safety, see runtime inputs or privileges, fully resolve dynamic code or detect all obfuscation. Hash mismatches indicate change, not malicious intent. Matching hashes do not establish benign behavior or approval authenticity. JSON lockfiles are not inherently tamper-proof. Complete compromise of trusted host, CI or reviewer identity is outside initial protection guarantees. A scanner has no enforcement power where not integrated; warn mode never confers approval.

## Pre-implementation security checkpoints
- Loader: choose path/link handling (including Windows junctions), supported formats, size/count/depth limits, parse limits, encoding and error/partial scan policy. Reject or explicitly report unsupported cases; never silently claim full coverage.
- Rules: confidence rubric and contextual evidence handling; record limitations and test benign counterexamples.
- Reports/CI: decide low-confidence high-severity enforcement and distinct exit codes; protect workflow/baseline; handle unsafe or sensitive evidence.
- Lockfile: path normalization, complete inventory (including otherwise unsupported bytes), trusted baseline, exact snapshot approval, atomic update, race assumptions and approval identity. Signed manifests deferred.
- Evaluation: verify dataset license, provenance, labels, availability and overlap; isolate final dataset and avoid executing samples.
- MCP: define exported metadata schema, capability uncertainty and canonicalization for integrity; no live tool calls.
