# ADR 0009: Bound hosted-model data egress

- Status: Accepted
- Date: 2026-08-10
- Extends: [ADR 0008](0008-ai-trust-boundaries.md)
- Sequencing revised by: [ADR 0010](0010-openai-80-20-recommendations.md)

## Context

A hosted model can only interpret a capture after some user-owned text leaves Weavance. That
disclosure is different from storing the text, validating model output, or deciding what may become
personalization. The provider-neutral `CaptureInterpreter` contract does not yet define which data
a hosted implementation may receive.

Sending all available history would be convenient, but it would make data exposure grow with the
application. Avoiding hosted models entirely would reduce disclosure but would also postpone the
first model role for which the existing contract was designed. The initial boundary should permit
one useful model-assisted workflow without creating general access to the user's account.

## Decision

This decision originally reserved the first hosted-model workflow for capture interpretation.
[ADR 0010](0010-openai-80-20-recommendations.md) later authorized a narrower recommendation-ranking
workflow first. The capture-interpreter allowlist below remains the governing boundary if hosted
interpretation is implemented.

### Hosted capture-interpretation egress allowlist

A hosted `CaptureInterpreter` may receive only:

| Data | Purpose |
|---|---|
| Text selected from the capture currently being interpreted | Propose typed tasks and starting actions |
| Reference time and time zone, when needed | Interpret relative dates without inventing a user location |
| Versioned task instructions and a provider-facing response schema | Constrain the provider response to the application contract |

Persistent application identifiers are not sent. If the provider-facing schema needs
cross-references within one request, the adapter uses request-scoped opaque references and maps
them to application identifiers locally.

The hosted capture-interpretation path will not receive:

- other captures, canonical tasks, actions, or re-entry checkpoints
- recommendation episodes, responses, outcomes, or behavioral history
- explicit preferences, learned hypotheses, or a user profile
- calendar, email, files, or other connected-source content
- application credentials, infrastructure details, or database access
- provider-side memory, threads, files, retrieval stores, or fine-tuning data

Adding any of these categories requires a later decision that states the purpose, minimum fields,
user control, retention, and tests. Storage in Weavance is never sufficient permission for egress.

### User awareness and control

Hosted interpretation must be deliberately enabled in a flow that identifies the provider and
states that the selected capture text will leave Weavance for processing. A deterministic path
remains available when hosted processing is disabled, refused, or unavailable.

Weavance will not claim that a semantic classifier can reliably remove sensitive information before
the call. The user may include sensitive information in the capture they choose to interpret, so
the disclosure must describe the actual data sent rather than imply that the application has made
the text anonymous or safe.

Background, bulk, or unattended model calls are outside this decision.

### Application enforcement

Provider adapters receive a typed, purpose-specific egress envelope rather than database models,
repositories, or unrestricted application context. A centralized policy validates the envelope and
rejects unknown or ineligible fields before the network call. If validation fails, the provider is
not called and the source record remains available for deterministic handling.

Routine logs, metrics, and traces record bounded metadata rather than capture text, prompts, or
responses. Weavance persists the original capture and the validated structured proposal through
their existing product records. It does not persist a duplicate raw provider request or response by
default.

The product decision record may include:

- provider, model, strategy, schema, and prompt-template identifiers or hashes
- egress-policy version and the categories included
- bounded request and response measurements, timing, and outcome classification

It must not include the user-authored or provider-generated text in operational telemetry.

### Provider requirements

A provider is eligible for hosted capture interpretation only if its API offering:

- does not use API inputs or outputs to train or improve general models under the chosen terms and
  configuration
- documents any provider-side retention period, access, deletion behavior, and relevant processing
  locations
- supports the lowest practical retention mode available for this workflow
- supports server-side credentials and encrypted transport
- does not require persistent provider-side conversation state or storage

The selection decision must record the provider's actual terms and configuration at that time. A
material change to training use, retention, processing location, subprocessors, or required stored
state triggers review before further calls.

### Required verification

Before hosted interpretation is enabled, tests must show that:

- only allowlisted fields can reach the provider adapter
- persistent identifiers and unrelated history are excluded
- prompts and responses do not enter routine telemetry
- provider or policy failure preserves the capture and uses the deterministic path
- only a fully validated proposal can enter interpretation history

Generated-behavior safety and evaluation remain separate requirements under
[ADR 0008](0008-ai-trust-boundaries.md). Satisfying this egress decision is necessary but not
sufficient to enable live hosted capture-interpretation output.

## Consequences

- The planned hosted capture-interpretation workflow has a small, reviewable disclosure surface.
- Interpretation quality cannot depend on unrelated history or cross-session personalization.
- A provider can be replaced without changing core domain contracts or granting broader access.
- Provider selection for hosted capture interpretation is blocked until current terms and
  configuration satisfy explicit criteria.
- Additional model roles or context categories require deliberate follow-up decisions.
