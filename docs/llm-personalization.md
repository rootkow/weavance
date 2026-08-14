# LLM and personalization principles

## Status

This document sets the high-level direction for using language models and adaptive personalization
in Weavance. It is intentionally a starting point for discussion, not a final architecture,
persistence model, provider choice, or implementation plan.

The distinct AI trust boundaries are accepted in
[ADR 0008](decisions/0008-ai-trust-boundaries.md). Bounded recommendation egress is implemented
under ADR 0010; broader generated-behavior enforcement, capture-interpretation egress, and
personalization eligibility remain future work. Later documents and architecture decisions will
define the evidence model, user controls, evaluation criteria, and delivery gates.

## Current state

Weavance does not learn durable preferences. The working prototype uses:

- a provider-neutral [interpretation contract](interpretation-contract.md)
- a deterministic line-based interpreter
- user review before proposed tasks and actions become canonical state
- a deterministic recommendation strategy and an opt-in model-assisted impact-effort strategy
  backed by OpenAI
- persisted bounded recommendation episodes, explicit responses, reported outcomes, and re-entry
  checkpoints

The hosted strategy can only select a request-scoped eligible reference and estimate relative
impact and effort; Weavance owns the displayed commitment and deterministic fallback. The current
UI does not yet collect useful recommendation context such as available time or an
easier-work request. The application also does not yet implement a generated-behavior safety policy
or personalization eligibility rules.

## Product intent

A model should help where language, ambiguity, and subjective judgment make rigid rules less
useful. It may help Weavance understand what the user meant, suggest a manageable starting point,
or make returning to interrupted work easier.

Over time, Weavance may adapt to what the user explicitly says, corrects, and reports. That
adaptation should feel like accumulated understanding rather than hidden profiling. The user
should be able to see what influences a suggestion and remain able to correct or override it.

The objective is not to maximize task completion, recommendation acceptance, time in the
application, or engagement. It is to help the user begin a useful bounded commitment and find a
manageable way back while preserving their authority.

## Guiding principles

### The user remains authoritative

Current instructions, explicit corrections, and deliberate task state have more authority than
model output or learned patterns. A model may propose; it does not silently decide. User authority
does not override generated-behavior safety or deterministic application invariants.

### Inference remains a proposal

Interpretations, estimates, decompositions, and recommendations must preserve uncertainty and
provenance. Plausible language is not evidence that a suggestion is correct.

### Safety belongs to the application

User-owned storage, disclosure to a provider, generated application behavior, and personalization
are different boundaries. Provider guardrails may help, but they cannot replace application policy.
Each live model path requires an explicit, scope-appropriate egress and generated-behavior design.
Broader model output or wider deployment requires evaluation across model-assisted,
deterministic, and fallback paths.
[ADR 0008](decisions/0008-ai-trust-boundaries.md) defines this separation.

### Important behavior stays bounded

Deterministic policy continues to enforce lifecycle state, eligibility, explicit boundaries, and
application invariants. Every recommendation remains one limited commitment with a clear entry
point, stopping condition, and concise reason.

### Learning stays inspectable and revisable

Personalization belongs to Weavance, not to the model. Initial personalization should use typed,
application-owned knowledge, not provider-side memory or hidden fine-tuning on one user's history.
Explicit preferences, episode-specific reports, and tentative learned patterns remain
distinguishable. Tentative patterns must be scoped, correctable, and lower authority than current
user intent. A replaceable model receives only the eligible context needed for one inference.

### Silence remains unknown

No response does not mean success, failure, avoidance, low motivation, or any other behavioral or
mental-state signal. Personalization uses explicit evidence rather than filling in missing events.

### Context is selected, not accumulated by default

A strategy should receive only the information relevant to its current job. Historical or
sensitive context is not exposed merely because it exists.

### Degraded behavior preserves ownership

The product should remain useful when a provider is unavailable. A deterministic fallback may be
more modest, but raw captures and canonical state remain accessible and model failure does not
silently discard user-owned information.

### Evaluation follows product boundaries

A suggestion is not successful merely because it was accepted or sounds convincing. Evaluation
must consider fidelity, policy adherence, boundedness, safety, honest explanations, and explicit
user-reported outcomes.

## Appropriate model roles

At a high level, a model may eventually help Weavance:

- interpret an unstructured capture as editable task and action proposals
- suggest a decomposition when a task is too vague or large to begin
- propose one bounded recommendation from policy-eligible actions and explicit context
- turn a user-authored checkpoint into a manageable re-entry suggestion
- ask one focused question when the answer would materially change the next step

These roles remain behind typed, provider-neutral boundaries. They do not make the model the source
of truth for canonical state or application policy. The workflow details and current implementation
gaps are documented in [Model-assisted workflows](model-assisted-workflows.md).

## Responsibilities a model does not receive

No model or recommendation strategy should:

- silently create, complete, archive, defer, or delete canonical work
- infer that work started or finished from acceptance, elapsed time, or silence
- invent deadlines, dependencies, preferences, personal facts, or mental states and present them as
  known
- provide instructions that facilitate harm or present itself as medical, mental-health, legal,
  financial, or emergency guidance
- autonomously control a calendar or schedule
- bypass deterministic policy because its output sounds reasonable
- turn a tentative behavior pattern into a permanent user trait
- receive unrelated historical or sensitive context

## Personalization at a glance

The intended direction distinguishes three kinds of information:

1. **Explicit facts and preferences** stated or confirmed by the user
2. **Episode evidence** describing a particular response or reported outcome
3. **Learned hypotheses** derived from repeated, relevant observations

Within safety and policy boundaries, current explicit intent wins when these conflict. A learned
hypothesis is a conservative input to a decision, not a diagnosis or durable truth about the user.
Later work will define evidence precedence, confidence, scope, contradiction, decay, confirmation,
and deletion in detail.

## Staged direction

The current sequence is:

1. Keep the implemented model-assisted impact-effort recommendation behind an explicit opt-in,
   bounded egress envelope, typed output, and deterministic fallback.
2. Expose meaningful explicit recommendation context in the UI.
3. Define and enforce the broader generated-behavior boundary from ADR 0008 for deterministic,
   hosted, and fallback paths.
4. Select a provider and implement model-assisted capture interpretation under ADR 0009.
5. Add user-managed explicit preferences.
6. Introduce conservative learned hypotheses with inspection and correction controls.
7. Compare strategies against explicit product and safety criteria before promoting them.

Each stage should receive its own focused design discussion before implementation.

## Deferred detail

Follow-up documents and decisions will answer:

- What generated behaviors require refusal, constraint, or review?
- What evidence may form a learned hypothesis, and how is authority resolved?
- What can the user inspect, confirm, correct, disable, export, or delete?
- Which provider and configuration satisfy ADR 0009 for hosted capture interpretation?
- What tests and measurements are required before a strategy is promoted?
