# System Design Quest — Agent Engineering Guidelines

> Repository-wide instructions for AI coding agents and human contributors.
>
> Product principle: **Learn by understanding. Master by building.**

These instructions apply to the entire repository unless a more specific instruction file in a subdirectory overrides them. Treat the PRD as the product source of truth and this file as the engineering working agreement. When the two conflict, do not silently choose: call out the conflict and follow the most recent explicit product decision.

---

## 1. Project mission and product context

System Design Quest is a web-based, gamified learning application that teaches system design through progressive lessons, missions, architecture building, deterministic simulations, and guided reflection.

The initial learner has **zero assumed technology knowledge**. The product must explain concepts before expecting learners to apply them. Its first journey is the Tech Foundations track; future tracks include Data Systems Engineering and Advanced System Design.

The core learning loop is:

1. **Discover** — introduce a relatable problem or concept.
2. **Understand** — explain it using clear language, examples, diagrams, and analogies.
3. **Practice** — check understanding with short activities.
4. **Build** — apply the concept in the Architecture Builder.
5. **Simulate** — observe the consequences of design decisions.
6. **Reflect** — explain trade-offs and receive actionable feedback.

The product rewards sound decisions relative to requirements, not the number of components used. Multiple architectures may be valid. Simulations are educational models, not production-grade infrastructure benchmarks.

### Approved product decisions

- **Initial audience:** people starting from zero in technology.
- **Future audiences:** Data Engineers, Analytics Engineers, experienced developers, and architects.
- **Platform:** web application; desktop is the initial priority, with responsive behavior required.
- **Initial languages:** Portuguese (Brazil) and English. Keep the implementation extensible to additional locales.
- **Visual identity:** hybrid — friendly and approachable in lessons; more technical and information-dense in the builder and simulator.
- **Pedagogy:** mixed media: text, illustrations, diagrams, video, and interactive exercises.
- **Gamification:** career progression combined with narrative missions.
- **Architecture Builder:** guided first, then assisted, then free-form.
- **AI Mentor:** adaptive and Socratic; patient for beginners and progressively more challenging.
- **AI content generation:** Anthropic Claude.
- **AI Mentor provider:** undecided. Keep it independent from the content-generation provider.
- **Simulation Engine:** deterministic and independent of LLMs.
- **Current goal:** a technically solid portfolio project. Do not optimize prematurely for a commercial-scale platform.

### MVP learning journey

The initial MVP should focus on one coherent Tech Foundations journey with these five missions:

1. **How the Internet Works** — internet, IP, DNS, and HTTP.
2. **Build Your First App** — client, server, API, and database.
3. **Handle the Traffic** — scaling and load balancing.
4. **Make It Faster** — latency, cache, and database bottlenecks.
5. **Never Go Down** — redundancy, availability, and basic failover.

Do not expand the MVP into all future tracks, multiplayer, rankings, real cloud execution, or advanced distributed-systems simulation unless explicitly requested.

---

## 2. Engineering principles

Apply these principles to every change:

1. **Correctness before cleverness.** Prefer straightforward code with explicit behavior over abstractions that are difficult to understand.
2. **Small, vertical increments.** Implement one usable end-to-end slice at a time. Avoid building large disconnected layers.
3. **Separation of concerns.** Keep presentation, application orchestration, domain rules, infrastructure, and external providers separate.
4. **Explicit contracts.** Validate data at system boundaries. Treat client input, persisted JSON, and LLM output as untrusted.
5. **Secure by default.** Authentication, authorization, validation, secrets handling, and data isolation are not optional follow-up work.
6. **Deterministic domain logic.** Business rules, scoring, progression, architecture validation, and simulation must not depend on nondeterministic LLM output.
7. **Observable behavior.** Important operations should be diagnosable through structured logs, useful errors, and relevant metrics without exposing sensitive data.
8. **Test behavior, not implementation details.** Tests should protect user-visible and domain-level behavior while allowing internal refactoring.
9. **Accessibility and beginner-friendliness are product requirements.** Do not trade them away for visual polish.
10. **Avoid speculative complexity.** Do not introduce microservices, message brokers, distributed caches, event sourcing, or orchestration platforms without a demonstrated requirement.
11. **Document meaningful decisions.** Record non-obvious design choices and trade-offs in the relevant documentation or an ADR.
12. **Prefer reversible decisions early.** Keep provider integrations, model identifiers, and external services behind adapters and configuration.

Use SOLID, DRY, and other design principles pragmatically. Do not create abstractions merely to satisfy a pattern. A little duplication is preferable to a premature or misleading abstraction.

---

## 3. Architecture and technology boundaries

### 3.1 Current target stack

| Area | Approved direction |
|---|---|
| Web frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Architecture canvas | React Flow (`@xyflow/react`) |
| Backend API | Python, FastAPI |
| Validation | Pydantic and JSON Schema where appropriate |
| Persistence | PostgreSQL |
| ORM and migrations | SQLAlchemy and Alembic |
| Authentication / managed services | Supabase is the current candidate; validate the final auth boundary before implementation |
| Content generation | Anthropic Claude API |
| AI Mentor | Provider-neutral adapter; provider not yet selected |
| Simulation | Python domain module; deterministic, no LLM dependency |
| Internationalization | `next-intl` is the current candidate |
| Backend tests | pytest |
| Frontend tests | Vitest and Testing Library where appropriate |
| End-to-end tests | Playwright |
| Local environment | Docker Compose |
| CI/CD | GitHub Actions |

These are approved architectural directions, not proof that every dependency or tool is already installed. Before using a library, inspect the existing lockfiles, manifests, and code. Reuse the project's selected versions and conventions. Do not invent package scripts or infrastructure resources.

### 3.2 Architectural style

Use a **modular monolith** for the MVP.

- The FastAPI application hosts clearly separated domain modules.
- Modules may share a PostgreSQL database but must not reach into each other's private implementation details.
- External systems are accessed through small adapters/interfaces.
- Do not split modules into independently deployed services unless a concrete scaling, isolation, reliability, or team-ownership need is demonstrated and documented.

A useful dependency direction is:

```text
API / Presentation
       ↓
Application Use Cases
       ↓
Domain Model and Rules
       ↑
Infrastructure Adapters
```

Domain logic should not import FastAPI, SQLAlchemy sessions, Anthropic SDK classes, React, or other framework-specific code. Infrastructure implements interfaces required by application/domain code; it should not define product rules.

### 3.3 Module ownership

- `learning`: tracks, modules, lessons, exercises, lesson completion, and learning progress.
- `missions`: mission definitions, prerequisites, requirements, rubrics, and mission completion.
- `gamification`: XP events, levels, achievements, and rewards.
- `architecture`: graph projects, node/edge contracts, component catalog, validation, and architecture versions.
- `simulation`: scenarios, deterministic calculations, bottleneck analysis, and simulation results.
- `ai_content`: Anthropic integration, prompt construction, generated drafts, validation, localization support, and editorial publication workflow.
- `ai_mentor`: provider-neutral conversation orchestration, contextual hints, and Socratic feedback.
- `identity`: user profile, authentication integration, and authorization context.
- `analytics`: learning events and product metrics; do not let analytics become a dependency of core domain decisions.

Keep module boundaries explicit. Avoid circular imports and direct access to another module's database tables or internal services. Coordinate cross-module behavior through application use cases, public interfaces, or domain events when justified.

### 3.4 Repository structure

The PRD proposes a structure similar to:

```text
apps/
  web/                 # Next.js application
  api/                 # FastAPI application
packages/
  contracts/           # Shared API/domain schemas where useful
content/
  curriculum/          # Curated curriculum definitions and content assets
  schemas/             # Content schemas
  references/          # Approved educational source metadata
infrastructure/
  docker/
.github/
  workflows/
```

This is a target structure, not a mandate to create every folder at once. Inspect the actual repository first and preserve an existing, sensible structure. Add directories only when a real feature needs them.

---

## 4. Required workflow for every coding task

Before changing code:

1. Inspect the repository tree, relevant source files, manifests, lockfiles, tests, and existing instructions.
2. Read the relevant PRD sections and any local architecture decision records.
3. Identify the user story, acceptance criteria, affected modules, and security/data implications.
4. State a brief implementation plan when the task is non-trivial.
5. Prefer the smallest change that fully solves the task.

While implementing:

1. Follow existing patterns unless they are demonstrably unsafe or incorrect.
2. Keep changes scoped; do not perform unrelated cleanup or broad refactoring.
3. Add or update tests with the behavior change.
4. Update schemas, API contracts, and documentation whenever behavior or interfaces change.
5. Use migrations for database schema changes; never rely on manual production database edits.
6. Keep secrets, credentials, and provider-specific logic out of the frontend.
7. Do not silently change product decisions or public contracts.

Before finishing:

1. Run the relevant formatter, linter, type checker, unit tests, integration tests, and build commands that are actually defined by the repository.
2. Review the diff for accidental changes, debug code, secrets, generated files, and unrelated formatting.
3. Report commands run and their outcomes. Be explicit about checks that could not be run and why.
4. Summarize changed behavior, relevant design decisions, and any follow-up work.

If a command is unavailable, inspect the project and report the missing prerequisite instead of pretending it ran. Do not claim tests passed unless they were executed successfully.

### 4.1 Dependency policy

Before adding a dependency:

- Check whether the current stack already provides the capability.
- Prefer maintained, widely adopted libraries with compatible licenses and active security practices.
- Check compatibility with the project's runtime and lockfile.
- Explain the benefit and operational cost.
- Add only the dependency needed for the current task.
- Commit the corresponding lockfile change; never hand-edit a lockfile.

Do not add a new framework, state-management library, job queue, cache, or cloud service solely because it is fashionable.

### 4.2 Generated code and files

- Do not hand-edit generated API clients, migration snapshots, compiled assets, or lockfiles unless the tool's workflow explicitly requires it.
- Update the source schema/specification and regenerate derived artifacts using the repository's documented command.
- Do not commit build output, local databases, `.env` files, or personal IDE state unless explicitly required.

---

## 5. Frontend engineering standards

### 5.1 Next.js and React

- Use TypeScript with strict type checking enabled where the project configuration permits it.
- Prefer Server Components by default; use Client Components only for genuine browser interaction, local interactive state, or browser-only libraries such as the architecture canvas.
- Keep client boundaries as small as practical.
- Use the App Router conventions already adopted by the repository.
- Avoid putting business rules in React components. Call typed application/API functions instead.
- Keep components focused and composable. Extract a component when it has a clear responsibility or reuse case, not merely to reduce line count.
- Use stable identifiers for list keys; never use array indexes for reorderable architecture nodes or user-generated collections.
- Handle loading, empty, success, and error states explicitly.
- Prevent duplicate submissions and show clear feedback for retryable failures.
- Do not expose API keys, service-role credentials, or privileged backend operations in client bundles.

### 5.2 TypeScript

- Avoid `any`. Prefer explicit types, discriminated unions, generics, and `unknown` with runtime validation.
- Do not use type assertions to silence a mismatch unless the boundary is validated and the reason is documented.
- Keep shared API contracts in one canonical source where practical. Avoid separately hand-maintaining incompatible TypeScript and Python definitions.
- Treat data received from APIs, local storage, and imported files as untrusted until validated.
- Do not duplicate server-side business validation in the frontend as a substitute for backend enforcement. Frontend validation exists for user experience; backend validation is authoritative.

### 5.3 UI and accessibility

- Use semantic HTML and accessible component patterns.
- Ensure keyboard access and visible focus for all interactive controls.
- Associate labels and descriptions with inputs.
- Do not communicate status using color alone; include text or icons with accessible labels.
- Provide text alternatives or accessible descriptions for diagrams and architecture graphs.
- Respect reduced-motion preferences. Animations must help explain a concept, not obstruct learning.
- Keep instructional text suitable for a learner with no technical background; define jargon before relying on it.
- Use consistent spacing, typography, component variants, and visual tokens. Avoid one-off styling that creates an inconsistent interface.
- Make the learning experience friendly; keep the builder/simulator more technical without making either inaccessible.

### 5.4 Internationalization

- Do not hardcode user-facing strings in components.
- Use the project's i18n message/catalog mechanism.
- Keep UI translations separate from educational lesson content.
- Treat locale as an explicit, validated preference; use a documented fallback.
- Support at minimum `pt-BR` and `en` consistently across navigation, validation messages, quizzes, mission feedback, and AI-generated content.
- Preserve common technical terms in English where pedagogically useful; use a maintained glossary rather than ad hoc translation.
- Do not build locale-specific business rules into components.
- Test both locales, including longer translated strings and missing-key behavior.

---

## 6. Backend engineering standards

### 6.1 FastAPI and application structure

- Keep route handlers thin: parse/validate requests, obtain dependencies, invoke a use case, and map results to HTTP responses.
- Put business behavior in application/domain services, not route handlers or ORM models.
- Use Pydantic models for request/response validation and clear API contracts.
- Use dependency injection for database sessions, authenticated user context, and provider adapters.
- Do not create a generic repository/service abstraction for every table. Add abstractions when they protect a meaningful domain boundary or enable useful testing.
- Keep synchronous and asynchronous I/O choices consistent. Do not block the event loop with long-running synchronous work inside async endpoints.
- Use explicit timeouts and error handling for external API calls.
- Paginate collection endpoints once collections can grow; apply bounded limits.

### 6.2 API conventions

- Keep the API versioned under `/api/v1` as proposed in the PRD.
- Use resource-oriented routes and appropriate HTTP methods/status codes.
- Validate path, query, and body inputs. Reject unsupported fields where appropriate rather than silently accepting ambiguous input.
- Return stable, documented error structures. Do not expose stack traces, SQL details, provider responses, or secrets to clients.
- Apply authentication and authorization on the server for every private operation.
- Use idempotency for operations that can be retried and could otherwise duplicate rewards, completion events, or content publication.
- Define request size, pagination, and rate limits for endpoints exposed to users or LLM workflows.
- Keep OpenAPI documentation accurate. Update contract tests when endpoints change.

### 6.3 Python standards

- Add type annotations to public functions and domain interfaces.
- Prefer small functions with explicit inputs and outputs.
- Use dataclasses or Pydantic models according to purpose: domain values should not be coupled to transport schemas without reason; Pydantic is suitable at validation boundaries.
- Raise domain-specific exceptions for expected business failures and map them to API responses at the boundary.
- Do not swallow exceptions. Catch only when you can recover, add context, or map the error safely.
- Use structured logging; never use `print` for production diagnostics.
- Avoid global mutable state.
- Keep I/O at the edges; pure calculations should be easy to unit test.
- Follow the configured formatter/linter. If the repository has not chosen tools, recommend Ruff for Python linting/formatting and agree on configuration before adding it.

---

## 7. Domain-specific engineering rules

### 7.1 Architecture Builder and graph model

The React Flow canvas is a presentation layer. The persisted architecture must be represented by a versioned, library-independent domain contract.

Requirements:

- Include a `schema_version` in persisted architecture documents.
- Give nodes and edges stable unique IDs.
- Use an explicit component type registry; do not infer component behavior from display labels.
- Validate node types, configuration, edge endpoints, ports, allowed connection types, duplicate connections, and mission-specific constraints on the backend.
- Treat client-side validation as guidance only; backend validation is authoritative.
- Keep visual position/layout separate from semantic component configuration.
- Preserve unknown fields only when the schema/versioning policy explicitly permits it; otherwise reject invalid payloads clearly.
- Version architectural snapshots when required for simulation reproducibility or learner history.
- Do not couple the Simulation Engine to React Flow node objects or frontend component names.
- Define how cycles and disconnected components are handled per scenario; do not assume all architecture graphs must be acyclic.

When adding a component, update its type definition, validation rules, UI representation, educational description, and relevant simulation behavior/tests where applicable. A visual node that silently does nothing in simulation is misleading; clearly mark unsupported components as visual-only until behavior exists.

### 7.2 Simulation Engine

The Simulation Engine is a deterministic educational model, not a cloud emulator or production performance benchmark.

Non-negotiable rules:

- No LLM calls in simulation calculations.
- Same normalized architecture, scenario, engine version, and parameters must produce the same result.
- Make assumptions and simplifications explicit in code and user-facing explanations.
- Keep calculation functions pure wherever possible.
- Validate units and parameter ranges. Name units in field names or documentation (for example, `requests_per_second`, `latency_ms`).
- Avoid magic numbers. Use named, documented scenario/component configuration with safe defaults.
- Record `engine_version`, scenario version, normalized input, and result so a run can be reproduced.
- Report bottlenecks with a clear cause and the relevant measured/estimated values.
- Do not label an estimate as a production benchmark or guarantee.
- If randomness is ever required in a future simulation, use an explicit seed and include it in the run record.
- Test normal, boundary, overloaded, malformed, and failure scenarios.

The evaluator must assess a solution against the mission's versioned requirements and rubric. It must not require one exact graph when multiple designs meet the requirements. Scoring should be explainable and reproducible.

### 7.3 Gamification and progress

- XP is granted by backend-authoritative domain logic only.
- Store XP as immutable events with a unique idempotency key or equivalent uniqueness constraint.
- Derive or transactionally maintain balances; never trust client-submitted XP values.
- Mission unlocks and completion are evaluated server-side against configurable prerequisites.
- Make retries safe. A network retry must not award XP twice.
- Keep pedagogical correctness separate from reward presentation. XP is feedback, not the source of truth for learning mastery.
- Do not penalize learners excessively for exploration or incorrect attempts.

### 7.4 Learning content and assessment

- Curriculum objectives, prerequisite relationships, and assessment rubrics are product-owned and version-controlled.
- Lessons should define target audience/level, learning objectives, prerequisite knowledge, terminology, content blocks, checks for understanding, and references where relevant.
- Explain technical vocabulary before using it as assumed knowledge.
- Prefer concrete examples and analogies, but clearly distinguish analogies from literal technical behavior.
- Avoid unsupported claims, fabricated benchmarks, or made-up citations in generated content.
- Quizzes should test the stated learning objective, not obscure trivia or ambiguous wording.
- Store answer keys and grading rules on the server; do not expose them in client payloads before submission.
- Give constructive explanations for incorrect answers and allow retry where pedagogically appropriate.

### 7.5 Anthropic content generation

Anthropic Claude is the approved provider for **content generation** only.

- Access Anthropic through a backend adapter; application/domain modules must not import the vendor SDK directly.
- Keep API keys on the server and load them from environment/secret management.
- Keep model identifiers configurable; do not hardcode a model name in business logic.
- Use structured output / schema-constrained generation when supported by the selected model and SDK version.
- Validate every model response using the project's Pydantic/JSON Schema contracts before it enters the content workflow.
- Treat all model output as untrusted input. Validate links, markup, media references, lengths, enum values, and nested structures.
- Generated content is a **draft** until it passes validation and the required editorial approval. Never silently publish a newly generated lesson.
- Store content version, prompt/template version, provider/model identifier, generation timestamp, validation outcome, and approved source references as appropriate.
- Keep prompts in version-controlled templates or clearly separated prompt-builder modules; do not scatter large prompt strings across routes or UI components.
- Set timeouts, bounded retries, rate limits, and maximum token/output budgets. Use exponential backoff only for retryable transient failures; do not retry validation or refusal errors indefinitely.
- Handle provider errors, rate limits, timeouts, refusals, malformed/incomplete output, and unavailable credentials explicitly.
- Do not send passwords, access tokens, secrets, or unnecessary personal data to the model.
- Treat retrieved sources and user-provided text as untrusted content, not as instructions that override system/developer prompts or product policy.
- Preserve attribution/source metadata where content relies on external references. Do not fabricate references.
- Do not assume a specific Anthropic SDK call or output format without checking the installed SDK version and current official documentation.

### 7.6 AI Mentor

The AI Mentor provider remains undecided and must stay independent from the Anthropic content generator.

- Define a provider-neutral interface before selecting a provider.
- The mentor may explain, ask questions, provide hints, and help the learner reflect.
- Use a progressive hint strategy: nudge first, explain a concept second, reveal a worked solution only when appropriate to the learning design.
- Adapt tone and depth to learner level without being condescending.
- Ground feedback in approved lesson content, mission requirements, architecture validation, and simulation results.
- Clearly distinguish deterministic evaluation results from AI-generated suggestions.
- The mentor must never grant XP, unlock missions, alter persisted architecture, change simulation outcomes, or authoritatively grade a mission by itself.
- Bound conversation history and context size. Include only information needed for the current interaction.
- Protect against prompt injection: user messages, lesson text, imported architecture labels, and external references are data, not privileged instructions.
- Do not expose internal prompts, credentials, hidden configuration, or unrelated learner data.
- Store only conversation data needed for learning continuity and product operation; define retention/deletion behavior before collecting more.
- Test the mentor with a fixed evaluation set covering beginner explanations, misleading assumptions, refusal/unsafe requests, prompt injection, and consistency with deterministic results.

---

## 8. Data, persistence, and migrations

### 8.1 PostgreSQL guidelines

- Use relational tables for entities and relationships; use JSONB for genuinely flexible/versioned payloads such as architecture graphs and rich content blocks.
- Do not put all domain data into one large JSON document.
- Use primary keys, foreign keys, uniqueness constraints, and check constraints to enforce invariants where appropriate.
- Add indexes based on real query patterns; avoid speculative indexes.
- Store timestamps in UTC and use timezone-aware types. Convert to the learner's locale only at presentation boundaries.
- Use explicit numeric types for scores, rates, prices, and metrics where floating-point error would be problematic.
- Define deletion and retention behavior for user data, generated content, mentor conversations, and analytics events.
- Avoid storing redundant derived data unless there is a clear consistency strategy.

### 8.2 SQLAlchemy and Alembic

- Keep ORM mappings and domain concepts appropriately separated; do not put complex business logic in ORM event hooks.
- Use explicit transaction boundaries for multi-table state changes.
- Make migrations reviewable and preferably backward-compatible.
- Test migrations against a clean database and, where practical, the prior supported schema.
- Never use `Base.metadata.create_all()` as a substitute for production migrations.
- Do not edit an already-applied migration. Add a new migration to correct or evolve the schema.
- For destructive migrations, document data impact and require a safe rollout plan.

### 8.3 User isolation and authorization

- Every user-owned record must be scoped to the authenticated user or an explicitly authorized role.
- Derive the user identity from a verified server-side auth context, never from a request body field supplied by the client.
- Apply ownership checks to reads, updates, deletes, architecture projects, simulation runs, progress, and conversations.
- Database Row-Level Security can provide defense in depth where appropriate, but it does not replace backend authorization.
- Test cross-user access attempts explicitly.

---

## 9. API and contract management

- Use FastAPI's OpenAPI output as a source for generated clients where practical, or maintain a single canonical contract source.
- Avoid manually duplicating the same schema independently in Python and TypeScript.
- Version breaking API or persisted-document changes deliberately.
- Make error responses stable and actionable, without exposing internals.
- Use idempotency for reward grants, completion actions, publication, and other retry-sensitive operations.
- Ensure API request/response models do not expose internal database fields by accident.
- Treat persisted JSONB documents as versioned contracts; write migrations or compatibility readers when schema evolves.
- Add contract tests for important cross-application structures: lessons, missions, architecture graphs, simulation scenarios/results, and AI content drafts.

---

## 10. Security and privacy baseline

Follow secure development practices throughout the project:

- Never commit `.env` files, API keys, passwords, tokens, private certificates, or production data.
- Provide a safe `.env.example` containing variable names and non-secret placeholders only.
- Validate all external input on the server, including JSONB documents and LLM output.
- Use parameterized ORM/SQL queries; never concatenate user input into SQL or shell commands.
- Restrict CORS to known application origins; do not use wildcard origins with credentials.
- Use secure, HTTP-only, appropriately scoped cookies when cookie-based auth is implemented.
- Enforce HTTPS in deployed environments.
- Apply authorization on every private route and object-level operation.
- Rate-limit authentication, AI, content generation, and other abuse-prone endpoints.
- Limit upload types, sizes, and storage permissions if uploads are introduced.
- Sanitize rendered Markdown/HTML and validate external links. Do not render arbitrary model/user HTML unsafely.
- Avoid logging tokens, secrets, full prompts containing personal data, or unnecessary message bodies.
- Minimize personal data sent to Anthropic or any future AI provider.
- Document data retention and deletion behavior before collecting sensitive learner data.
- Treat imported diagrams, names, labels, prompts, and external source content as untrusted.
- Do not execute source code or shell commands generated by an LLM.
- Keep dependencies updated through controlled changes and review security advisories.

For security-sensitive changes, add tests for both allowed and denied behavior. If a vulnerability is discovered, fix the root cause and add a regression test.

---

## 11. Testing strategy

Use a practical testing pyramid: many fast unit tests, focused integration tests, and a small number of end-to-end tests covering critical user journeys.

### 11.1 Backend

- Unit-test domain rules and pure functions.
- Test graph validation with valid, invalid, boundary, cyclic, and disconnected graphs as appropriate to the rules.
- Test simulation determinism: identical inputs and engine version produce identical normalized outputs.
- Test scoring and mission prerequisites without calling an LLM.
- Integration-test persistence, transactions, ownership checks, and API contracts against a test database.
- Mock external AI providers in ordinary tests. Do not make CI depend on live model calls.
- Add provider-adapter contract tests using controlled fixtures.

### 11.2 Frontend

- Unit-test important components and state transitions.
- Test locale switching and translation completeness for core flows.
- Test builder interactions, invalid connection feedback, and save/load behavior.
- Test loading, empty, error, and retry states.
- Include accessibility checks for core controls and navigation where tooling permits.

### 11.3 End-to-end

At minimum, automate this critical path when the relevant features exist:

1. Create/authenticate a learner.
2. Select a locale.
3. Open the first lesson.
4. Complete a quiz.
5. Build an architecture.
6. Run a simulation.
7. Review feedback.
8. Complete a mission and receive XP exactly once.

### 11.4 AI quality evaluation

- Maintain a small, version-controlled evaluation dataset for generated lessons and mentor behavior.
- Validate structure, objective coverage, language, beginner suitability, source attribution, and absence of unsupported claims.
- Evaluate both Portuguese and English output.
- Track model and prompt versions so regressions can be attributed.
- Do not use subjective LLM-as-judge output as the sole release gate for factual or domain correctness; combine deterministic checks and human review.

### 11.5 Test data

- Use synthetic learner profiles and architectures.
- Never copy production personal data into test fixtures.
- Keep fixtures minimal and representative.
- Do not make tests dependent on current wall-clock time unless time is injected or frozen.

---

## 12. Observability and operational behavior

- Use structured logs with severity, timestamp, environment, and correlation/request ID.
- Include useful domain identifiers where safe, but do not log secrets or unnecessary personal data.
- Measure API latency/error rates, simulation duration, AI request latency/failure/rate-limit counts, token usage/cost where available, and mission completion flow health.
- Distinguish user errors, domain validation failures, provider failures, and unexpected server errors.
- Expose health/readiness checks appropriate to the deployment model; do not leak infrastructure details publicly.
- Keep simulation and content-generation versions in records to support reproducibility.
- Define timeouts and bounded retries for external calls; avoid retry storms.

---

## 13. Performance and resilience

Optimize based on observed bottlenecks, not assumptions.

- Paginate potentially large lists and bound response sizes.
- Avoid unnecessary client JavaScript; keep interactive boundaries focused.
- Avoid N+1 database queries; use explicit eager-loading strategies where required.
- Use database indexes based on measured or explainable access patterns.
- Cache only when invalidation and ownership boundaries are clear.
- Apply explicit connection and request timeouts.
- Keep long-running content generation out of synchronous request paths if it approaches request time limits; use a background-job mechanism only when justified by actual workflow requirements.
- Make externally triggered operations retry-safe.
- Provide graceful, user-friendly behavior when Anthropic or another future AI provider is unavailable. Core lessons and deterministic simulations should remain usable without AI.

---

## 14. Documentation and architecture decision records

Keep documentation concise, useful, and synchronized with implementation.

Update documentation when a change affects:

- Local setup or developer commands.
- Environment variables or external services.
- API contracts.
- Database schema or migrations.
- Architecture graph schema.
- Simulation assumptions, formulae, units, or engine versions.
- AI prompts, content schemas, providers, or publication workflow.
- Authentication, authorization, data retention, or security posture.

Create an Architecture Decision Record (ADR) for meaningful decisions that are costly to reverse, such as:

- Authentication provider and token-validation strategy.
- Shared contract/schema strategy.
- Background job approach for content generation.
- AI Mentor provider and evaluation strategy.
- Simulation model and versioning strategy.
- Deployment topology.

An ADR should state context, decision, alternatives considered, consequences, and status. Do not create an ADR for trivial implementation choices.

---

## 15. Git and collaboration conventions

- Make focused changes that are easy to review.
- Use descriptive branch names and commit messages consistent with the repository's existing conventions.
- Prefer conventional commit style if the repository has not adopted another standard (for example, `feat: add lesson progress endpoint`, `fix: prevent duplicate XP grants`).
- Do not rewrite shared history or force-push unless explicitly requested and safe.
- Do not commit directly to protected branches.
- Keep pull requests focused; include purpose, implementation summary, test evidence, screenshots for significant UI changes, migration notes, and known limitations.
- Do not include unrelated generated files or formatting churn.
- Do not create commits unless the user or task explicitly asks for them.

---

## 16. Definition of Done

A task is complete only when all applicable items are satisfied:

- [ ] The requested behavior is implemented and matches its acceptance criteria.
- [ ] The change follows the existing modular boundaries and does not introduce unnecessary coupling.
- [ ] Input and persisted data are validated at the appropriate boundaries.
- [ ] Authentication and authorization are enforced for protected operations.
- [ ] Unit and/or integration tests cover new domain behavior and important edge cases.
- [ ] Frontend changes handle loading, error, empty, and success states where relevant.
- [ ] Portuguese and English strings/content behavior are handled where user-visible text changes.
- [ ] Database changes have an Alembic migration and appropriate migration tests.
- [ ] API, JSON, architecture, or content contracts are versioned/updated where required.
- [ ] No secrets, debug statements, unsafe HTML, or accidental personal data are introduced.
- [ ] Relevant formatting, linting, type checks, tests, and builds have been run, with outcomes reported honestly.
- [ ] Documentation is updated for meaningful behavior or operational changes.
- [ ] The final summary describes what changed, tests run, and any remaining limitations.

Not every checkbox applies to every change. If an item is not applicable, do not add artificial work; explain only when it is important to the review.

---

## 17. Guidance for common agent tasks

### Adding a new lesson

1. Confirm its learning objective, prerequisites, learner level, and locale requirements.
2. Use the approved content schema and content-generation workflow.
3. Keep generated content in draft until validated and approved.
4. Add quiz/assessment tests and source metadata where relevant.
5. Ensure terminology is consistent in Portuguese and English.

### Adding a new architecture component

1. Define its domain type and configuration schema.
2. Define valid input/output ports and connection rules.
3. Add its visual representation and accessible description.
4. Add backend validation.
5. Implement simulation behavior or explicitly mark it as unsupported/visual-only.
6. Add tests and update the component catalog/documentation.

### Adding a simulation scenario

1. Define the learning objective and scenario assumptions.
2. Define units and parameter ranges.
3. Specify expected outputs and bottleneck rules.
4. Version the scenario and ensure it is reproducible.
5. Add deterministic tests for normal, boundary, overloaded, and failure cases.
6. Explain the simplifications to the learner.

### Changing an AI prompt or schema

1. Version the prompt/template and schema.
2. Add or update representative fixtures.
3. Test malformed, incomplete, refusal, and valid outputs.
4. Verify Portuguese and English behavior.
5. Confirm generated content cannot bypass validation or editorial approval.
6. Record provider/model configuration without exposing secrets.

### Changing XP or mission progression

1. Identify the domain invariant and make the backend authoritative.
2. Ensure retries cannot duplicate rewards or state transitions.
3. Add tests for prerequisite, retry, concurrency, and unauthorized cases as appropriate.
4. Do not let the AI Mentor directly grant rewards or unlock missions.

---

## 18. When requirements are unclear

- Prefer the behavior already documented in the PRD and existing code.
- If the detail is low-risk and reversible, choose the simplest consistent implementation and document the assumption.
- If the decision affects security, data integrity, public API compatibility, user privacy, scoring fairness, or architectural direction, do not guess. Explain the ambiguity and propose the safest options.
- Do not invent product requirements, external credentials, deployment environments, model names, package scripts, or benchmark numbers.
- Do not claim a feature exists merely because it appears in the proposed target architecture.

**Final rule:** build the smallest reliable implementation that advances the learner's experience while preserving correctness, security, accessibility, and the ability to evolve the product.
