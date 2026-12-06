# Muse connector design — UK tax return calculator

How the user's Muse calls the engine, and what the connector is and is not.
Drafted 6 Dec 2026, alongside the figures sheet v1. Build in Sprint 3
(21–27 Dec 2026); the thinking is settled now so the Build/CTO hire builds
against it.

## What the connector is

A local, credential-free compute connector wrapping the deterministic engine
in the public repo (`gizmoabhinav/uk-tax-return-calculator`). The engine is
code, not a service: there is no server, no account and no API key for
computation. The connector is a thin wrapper — it passes structured input to
the engine and returns structured output. The user's Muse calls it; the Muse
never computes a figure in tokens.

This fits the four pillars exactly: privacy (no personal data leaves the
user's browser/account — the connector only ever handles the figures the
Muse passes it, and only test figures anywhere the team can see);
security (nothing to breach — no server, no store); precision (the engine
computes, the connector only carries); token-efficient (one compute call,
figures only).

## Operations (v1)

Four operations. No more in v1 — every extra operation is a token cost and
a surface to verify.

1. `get_figures(year)` — returns the verified figures library for the tax
   year as compact JSON: every rate, allowance and threshold with its source
   rule ID. Read once per tax year and cached; the Muse does not re-fetch
   it per return.
2. `validate_inputs(inputs)` — schema-checks the structured return inputs
   (employment, dividends, savings, CGT events, pension contributions,
   allowances claimed) against strict schemas. Unknown events are a hard
   stop with a named error, never silently resolved. Returns the validated
   input set, or the failure.
3. `compute_return(inputs)` — THE one compute call. Structured inputs in;
   structured figures out: tax due, per-box figures for the SA100 and
   supplementary pages, evidence references, flags. Figures only, with
   short rule IDs as sources. No prose, no explanation — explanations are a
   separate, user-requested step.
4. `filing_pack(computation_id)` — returns the formatted trust artifact:
   per-box figures, evidence sheet, flags sheet, as a document. The single
   thing the user reviews before submission.

## What it is not

- Not a filing submitter in v1. Filing is guided only: the Muse walks the
  user through HMRC's online service box by box with the pack's figures.
  Direct filing needs HMRC software recognition / MTD APIs — a later
  regulatory project, not Sprint 3.
- Not an HMRC API client. There is no HMRC API in v1; the engine works from
  the verified figures library, not a live HMRC feed.
- Not a data store. The connector holds no records between calls. The Muse
  holds the user's records (their accounts, their memory); the engine holds
  the rules.

## Credentials

None for computation — it works on user-supplied records. The v2 filing
credential is HMRC Government Gateway authorisation (OAuth 2.0
authorization-code flow), held by the user, with per-filing approval, never
stored by the agent or the connector. Per the custom-connector-setup rules,
any credential goes through the secure access flow only — never a password,
session cookie or token in chat, files or logs.

## Token budget (per return)

- 1 × `get_figures` per tax year (amortised across all returns that year).
- 1 × `validate_inputs`, 1 × `compute_return`, 1 × `filing_pack` per
  return.
- Responses are compact JSON with short rule IDs. No per-line-item
  round-trips. No re-derivation: deterministic means the same inputs always
  return the same outputs, so a second call is a free re-check, not new
  reasoning.
- The Muse's own token spend is gathering, asking and explaining — never
  arithmetic.

## The skill

A Muse skill (`uk-tax-return`) saved alongside the connector doc, teaching
the user's Muse the journey:

1. Gather — pull every record from the user's connected accounts first;
   ask plain questions only for what no account holds.
2. Validate — call `validate_inputs`; stop on an unknown event.
3. Compute — call `compute_return` once.
4. Present — figures with sources, in plain English, in the user's
   context.
5. Stage — call `filing_pack`; everything to the approval edge.
6. The user reviews, approves and submits, and stays legally responsible.

The skill also carries the standing rules: never compute in tokens, never
invent tax law, never silently resolve a flag, calculator not advice.

## Build sequence (Sprint 3)

1. The engine exposes a JSON interface in the repo (stdin/stdout or a
   local CLI) — Build/CTO owns this; it is the only new code the connector
   needs.
2. Scaffold the connector docs (`scaffold-connector-docs --provider
   uk-tax-calculator` into `~/workspace/custom-connectors/`).
3. Write the helpers: each operation calls the engine by full path, with
   the credential (v2 only) via the secure surrogate — secrets never in
   files, chat or logs.
4. Verify with a real read (`get_figures` for 2026/27) then the exact
   operation (`compute_return` on the spec §13 checklist cases, including
   the HMRC toolkit Ms Davy example).
5. Precision test suite: one test case per scenario in the register;
   hinge numbers re-checked twice.
6. Privacy & security review (the second new gate): no personal data in
   any operation's inputs, outputs or logs; test figures only outside the
   user's account.
7. Save the workflow as the connector doc plus the skill.

## Open questions (for the Build/CTO hire)

- Engine runtime: Node or Python — whichever the helper can invoke
  deterministically in the Muse sandbox.
- Where compute runs for real user data: in the user's browser (the
  privacy pillar) with the connector calling the local engine, or in the
  sandbox for test figures only. Real returns must not be computed on data
  that left the user's account.
- How the helper finds the engine: a repo checkout path, or a packaged
  release. Decided in Sprint 3; the interface (JSON in/out) is fixed now
  and does not depend on it.
