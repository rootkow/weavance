# AGENTS.md

This file defines the working agreement for contributors and coding agents. Keep the workflow
generic; adapt a new repository by changing the project configuration below rather than rewriting
the rest of the file.

## Project Configuration

- Default branch: `main`
- Branch prefixes: `feature/`, `fix/`, `docs/`, and `chore/`
- Full validation command: `make check`
- Long-lived documentation: `docs/`
- Documentation index: `docs/index.md`
- Architecture decision records: `docs/decisions/`
- Backlog: the `rootkow` **Weavance** GitHub Project, managed with `gh`
- Initial status for new backlog items: `Backlog`

Update these values when copying this file to another project. Leave a setting out only when the
project genuinely does not use that part of the workflow.

## Working Principles

- Treat documentation as part of the product, not as cleanup after implementation.
- Keep each unit of work focused enough to review, verify, and revert independently.
- Prefer evidence from the repository, tests, and linked sources over assumptions.
- Preserve user changes and unrelated work already present in the worktree.
- Distinguish current behavior from proposals, plans, and future work.
- Record enough context that someone returning later can understand what changed, why it changed,
  and what remains open.

## Unit-of-Work Workflow

### 1. Orient

Before changing files:

1. Read the applicable `AGENTS.md` files and relevant project documentation.
2. Inspect the current branch, worktree status, and recent context.
3. Identify the files and behavior that are in scope.
4. Note existing user changes and do not overwrite or include them without explicit agreement.

For a review, explanation, or diagnosis, remain read-only unless the request also authorizes a
change.

### 2. Start from an up-to-date default branch

Each implementation or documentation unit begins from the configured default branch:

1. Confirm that the worktree is safe to switch.
2. Update the default branch from its remote using a fast-forward-only pull.
3. Create one dedicated branch using an allowed prefix that matches the work type.
4. Report the intended branch name before editing files.

Do not mix unrelated work in the same branch or pull request. If existing changes prevent a safe
branch switch, stop and agree on how to preserve them.

### 3. Define the outcome

Before implementation, establish:

- the requested outcome and acceptance criteria
- relevant constraints, non-goals, and compatibility requirements
- the smallest coherent change that satisfies the request
- the verification needed in proportion to the change's risk
- documentation, decisions, or backlog updates that belong to the same unit of work

Make reasonable, low-risk assumptions when repository evidence supports them. Surface assumptions
that could materially change scope or behavior.

### 4. Implement deliberately

- Make the smallest cohesive change that fully handles the requested outcome.
- Follow established architecture, naming, formatting, and test patterns.
- Avoid drive-by refactors and speculative abstractions.
- Add or update tests when behavior changes or a regression needs protection.
- Keep generated files, migrations, fixtures, schemas, and examples synchronized when applicable.
- Recheck the worktree during the change so unrelated files are not accidentally included.

### 5. Keep the documentation current

Update documentation in the same pull request when a change affects behavior, interfaces,
architecture, setup, operations, constraints, or project status.

Documentation should answer four questions:

1. What is true now?
2. Why was this approach chosen?
3. How can someone use or verify it?
4. What remains incomplete, uncertain, or blocked?

Use the appropriate durable record:

- Update user or contributor guides for observable behavior and workflows.
- Update architecture or contract documents for system boundaries and interfaces.
- Update scope or status documents when implementation progress changes.
- Add an architecture decision record when a durable or difficult-to-reverse decision is made.
- Update the documentation index when adding, removing, or renaming a long-lived document.

A decision record should normally include status, date, context, decision, consequences, and links
to related or superseded decisions. Preserve meaningful alternatives, dependencies, and open
questions. Do not present planned behavior as implemented behavior, and do not copy stale facts
forward merely because they appeared in an earlier document.

### 6. Verify the result

Before committing:

1. Review the complete diff for correctness, clarity, secrets, and accidental changes.
2. Run focused checks while iterating.
3. Run the configured full validation command before handoff.
4. Build or lint documentation when documentation changed.
5. Confirm the final worktree contains only the intended unit of work.

If a check cannot run, report the exact command, the reason, and what remains unverified. Do not
describe a unit of work as complete while required validation is failing or unknown.

### 7. Commit and publish

For each completed unit of work:

1. Stage only the intended files.
2. Create a concise commit that describes the outcome.
3. Push the branch with upstream tracking.
4. Open a separate draft pull request against the configured default branch unless requested
   otherwise.
5. In the pull request, summarize what changed, why it changed, its impact, and the checks run.
6. Monitor the required CI checks and address failures introduced by the change.

The unit of work is complete only when the requested result is implemented, local verification
passes, the pull request exists, and all required CI checks pass.

## Backlog Workflow

When a backlog item has been agreed:

1. Search the configured project for duplicates before creating anything.
2. Create a draft item with a concise outcome-oriented title and enough context to resume later.
3. Set its status to the configured initial backlog status.
4. Preserve stated open questions, dependencies, constraints, and non-goals.
5. Leave unspecified fields unset instead of inventing values.

Project-only backlog updates do not require a branch, commit, or pull request. Do not add an idea to
the backlog merely because it came up in discussion; first establish that it is an agreed follow-up.

## Communication and Handoff

- Lead with the outcome and keep progress updates concise.
- State the branch name and intended scope before editing.
- Call out blockers early, including authentication, permissions, missing dependencies, and failing
  external systems.
- At handoff, report the changed files, commit, branch, pull request, verification performed, CI
  status, and any remaining decisions or follow-ups.
- Never claim a push, pull request, deployment, or passing check without confirming it.

## Safety Boundaries

- Do not commit credentials, tokens, private data, or local-only configuration.
- Do not perform destructive or difficult-to-recover actions without clear authorization and exact
  target verification.
- Do not rewrite shared history or force-push unless explicitly requested and justified.
- Do not silently resolve product, security, privacy, legal, or operational questions that require
  owner judgment; document the decision point and request direction.
