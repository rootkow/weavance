# ADR 0010: Use Claude Sonnet 4.6 for initial hosted interpretation

- Status: Accepted
- Date: 2026-08-10
- Depends on: [ADR 0009](0009-hosted-model-data-egress.md)
- Provider facts reviewed: 2026-08-10

## Context

ADR 0009 limits the first hosted-model role to capture interpretation and defines what may leave
Weavance. The next decision is which provider and model should be evaluated behind the existing
`CaptureInterpreter` contract.

The selection needs schema-constrained output, a stateless request path, documented data use and
retention, server-side credentials, bounded cost, and a straightforward Python integration. It must
also preserve the deterministic interpreter and provider-neutral domain contracts.

Provider policies and model catalogs change. This decision records the facts reviewed on the date
above and requires re-verification before activation rather than treating vendor documentation as a
permanent guarantee.

## Options considered

| Option | Relevant fit | Main tradeoff |
|---|---|---|
| Anthropic Claude API | Structured outputs, Python/Pydantic helpers, ZDR-eligible Messages API features, and US-only inference on Claude 4.6 and later | ZDR must be confirmed for the organization; US-only inference costs more than global routing |
| OpenAI API | Structured outputs, Python/Pydantic helpers, stateless endpoints, and no API training by default | Default abuse-monitoring retention is up to 30 days; reduced-retention controls require approval and careful endpoint configuration |
| Google Vertex AI | Response schemas, no training without permission, configurable caching, regional controls, and a documented zero-retention path | Google Cloud project, IAM, caching, and abuse-monitoring configuration add operational scope to the first integration |

All three could satisfy the functional contract. Anthropic's direct API offers the clearest small
first step for this repository because the same Messages API path supports structured outputs,
retention controls, and request-level inference geography without adding a cloud platform layer.
This is an integration choice, not a claim that one provider is universally safer or more capable.

## Decision

The first hosted `CaptureInterpreter` will target:

- provider: Anthropic's first-party Claude API
- endpoint: the stateless Messages API
- model: the pinned `claude-sonnet-4-6` model ID
- response mode: JSON structured outputs using a provider-facing schema
- inference location: US-only through `inference_geo="us"`

Claude Sonnet 4.6 is selected instead of a smaller model for the first evaluation because it
supports request-level US-only inference and is positioned as a fast general-purpose model. The
bounded capture workflow keeps its token cost small. At the review date, published standard pricing
is $3 per million input tokens and $15 per million output tokens, with a 1.1x multiplier for US-only
inference. A less expensive model may replace it only after the same evaluation suite shows
acceptable fidelity and safety behavior.

### Required provider configuration

No real user capture may be sent until all of the following are verified for the API organization
and workspace:

- a Zero Data Retention arrangement is active for the Messages API and Claude Sonnet 4.6
- the workspace permits only US inference and requests explicitly set `inference_geo="us"`
- input and output sharing for model training or provider feedback is not enabled
- no Console or Workbench workflow is used with real capture text
- no files, tools, web access, batches, managed agents, provider memory, or persistent conversation
  resources are enabled

The implementation must fail closed if it cannot establish the required configuration. It must not
silently fall back to Anthropic's standard retention or global inference. The user-facing hosted
processing disclosure must name Anthropic and the verified retention and processing configuration.

Structured-output schemas contain only static field names, descriptions, and constraints. User
content must appear only in the request message, never in schema property names, enum values,
constants, patterns, or descriptions. Anthropic documents temporary compiled-schema caching even
when prompts and responses use ZDR.

### Application integration

The provider SDK remains inside an Anthropic-specific adapter. Core requests, proposals,
orchestration, and persistence do not gain Anthropic-specific fields.

The adapter will:

1. accept only the validated egress envelope defined by ADR 0009
2. translate application identifiers to request-scoped references
3. make one bounded, non-streaming structured-output request
4. map request-scoped references back to local identifiers
5. validate the complete result against `InterpretationProposal`
6. return a typed proposal or a classified failure to the existing orchestration layer

Provider timeouts, retries, token limits, and cost limits must be explicit. Transport failure,
timeout, or invalid output preserves the raw capture and may use the deterministic fallback. A
provider safety refusal is not retried through another strategy merely to obtain output; it is
handled by the application generated-behavior policy. Raw requests and responses are not persisted
or logged.

### Activation and evaluation gate

Provider selection does not authorize live output. Before the hosted interpreter can be enabled:

- ADR 0009's egress enforcement and tests must be implemented
- the generated-behavior policy required by ADR 0008 must be decided and implemented
- synthetic and deliberately consented evaluation captures must cover task fidelity, provenance,
  invented deadlines or facts, refusal behavior, schema validation, and mixed-content captures
- latency, token use, cost, fallback rate, and validation failures must be measured
- user review must remain required before proposals become canonical state

Real captures must not be pasted into provider consoles during prompt development. Prompt and model
evaluation uses repository fixtures or deliberately consented test data.

## Change control

The model ID, provider API version, prompt-template version, schema version, and provider
configuration are recorded with each accepted proposal. A model or provider change must rerun the
evaluation suite. A change to training use, retention, ZDR eligibility, processing geography, or
required stored state blocks hosted calls until this decision is reviewed.

## Consequences

- The next implementation can target one concrete SDK and model while core contracts stay neutral.
- US-only inference and Sonnet pricing cost more than global routing or a smaller model.
- ZDR availability becomes a deployment prerequisite rather than an assumed provider property.
- The deterministic interpreter remains the only active path until privacy, behavior, and
  evaluation gates all pass.
- Model promotion or provider replacement is evidence-driven and remains reversible.

## Sources reviewed

- [Anthropic API and data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention)
- [Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- [Anthropic commercial data training policy](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training)
- [Anthropic data residency](https://platform.claude.com/docs/en/manage-claude/data-residency)
- [Anthropic models overview](https://platform.claude.com/docs/en/about-claude/models/overview)
- [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [OpenAI API data controls](https://developers.openai.com/api/docs/guides/your-data#default-usage-policies-by-endpoint)
- [OpenAI model capabilities](https://developers.openai.com/api/docs/models)
- [Vertex AI zero data retention](https://cloud.google.com/vertex-ai/generative-ai/docs/vertex-ai-zero-data-retention)
- [Vertex AI controlled JSON generation](https://cloud.google.com/vertex-ai/generative-ai/docs/samples/generativeaionvertexai-gemini-controlled-generation-response-schema-2)
