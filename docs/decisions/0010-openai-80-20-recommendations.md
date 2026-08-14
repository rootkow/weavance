# ADR 0010: Opt-in OpenAI 80/20 recommendation ranking

- Status: Accepted
- Date: 2026-08-14
- Extends: [ADR 0008](0008-ai-trust-boundaries.md)
- Revises: [ADR 0009](0009-hosted-model-data-egress.md)

## Context

The deterministic recommender is transparent and reliable, but sparse task metadata makes it weak
at identifying work with disproportionate payoff. The first useful hosted-model experiment should
improve that decision without turning Weavance into an autonomous agent or letting a provider
change canonical state.

ADR 0009 reserved the first hosted workflow for capture interpretation. This decision revises only
that sequencing constraint. Its data-minimization, user-awareness, telemetry, provider, and failure
requirements continue to apply.

## Decision

Weavance may use the OpenAI Responses API as an opt-in recommendation strategy. The default remains
the deterministic strategy. An operator deliberately enables the hosted path with
`WEAVANCE_RECOMMENDATION_STRATEGY=model_assisted_impact_effort` and an API key.
The application names the provider-neutral responsibility `model-assisted-impact-effort`; OpenAI
is the current adapter rather than part of the strategy abstraction's name.

The strategy applies the 80/20 rule as a relative ranking heuristic: prefer a supplied action that
appears capable of high useful impact for low effort, without equating “shortest” with “best.” The
default model is [`gpt-5.6-luna`](https://developers.openai.com/api/docs/models/gpt-5.6-luna),
selected for an efficient single-call ranking workload, and remains configurable so evaluation can
change the deployment choice without changing the contract.

### Egress envelope

After deterministic policy removes ineligible work and applies available-time filtering, the
provider adapter may receive only:

- request-scoped references such as `candidate_1`
- active task title and starting-action text
- deadline date, importance level, and maximum duration when already recorded
- explicit available minutes and easier-work preference
- versioned ranking instructions and the structured response schema

The call does not include persistent IDs, raw captures, other capture text, episode or outcome
history, re-entry notes, explicit free-text constraints, credentials, connected sources, or a user
profile. Expanding this envelope requires another decision.

### Output and application authority

The provider can return only one request-scoped candidate reference and relative `low`, `medium`,
or `high` impact and effort estimates. It cannot generate the displayed action, stopping condition,
or explanation prose. Weavance validates the reference locally, creates a deterministic explanation
from the estimates, and persists the episode through the existing bounded lifecycle.

Canonical eligibility, recent-task exclusion, available-time filtering, task state, references,
episode transitions, and fallback remain application-owned. Model estimates are visibly described
as estimates based on task wording.

### Provider data and failure behavior

Requests set `store=false`, do not create conversations, and do not use provider-side memory,
files, retrieval, tools, or background mode. OpenAI states that API data is not used to train its
models unless the customer opts in. Under default controls, prompts and responses may still appear
in abuse-monitoring logs for up to 30 days; eligible accounts may separately configure Modified
Abuse Monitoring or Zero Data Retention. Enabling this strategy acknowledges that actual provider
boundary. The current terms are documented in OpenAI's
[API data controls](https://developers.openai.com/api/docs/guides/your-data#default-usage-policies-by-endpoint).

Routine Weavance telemetry records provider outcome metadata, strategy, and model identifiers but
not candidate text, prompts, responses, or the API key. A timeout, refusal, network failure,
malformed structured response, or unknown reference causes the request to use the deterministic
strategy. Provider failure never removes or rewrites the user's tasks.

## Consequences

- Weavance can infer a practical high-impact, low-effort next task while retaining one bounded
  commitment.
- The model has no authority to invent tasks, instructions, or application references.
- Hosted disclosure is limited but real; task and action wording may be sensitive and may be
  retained in default abuse-monitoring logs.
- Recommendation quality and latency need dogfooding and representative evaluation before this
  strategy becomes a default or supports more context.
- Capture interpretation remains deterministic until a separate provider-backed implementation
  satisfies its own delivery requirements.
