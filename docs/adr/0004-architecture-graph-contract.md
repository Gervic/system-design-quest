# ADR 0004 — Architecture graph: a versioned, library-independent contract owned by the backend

Status: accepted

## Context
The Architecture Builder uses React Flow, but `CLAUDE.md` (7.1, 9) requires the persisted architecture to be a
versioned domain document that does not depend on the canvas library, with backend validation as the authority, and
asks to avoid maintaining separate Python and TypeScript schemas by hand. The same document feeds mission checks
and the Simulation Engine, so it must stay stable and reproducible.

## Decision
- **Document shape (`schema_version` `"1.0"`):** `{schema_version, nodes[], edges[]}`. A node is
  `{id, type, position{x,y}, config{}}`; an edge is `{id, source, target}`. `position` is layout only and is kept
  apart from the semantic `config`. React Flow objects never cross the API.
- **Pydantic is the canonical definition** (`app/modules/architecture/graph.py`). Models forbid extra fields, so
  unknown data is rejected, not preserved. Limits: 100 nodes, 300 edges, bounded coordinates, ids matching
  `[A-Za-z0-9_-]{1,64}`, up to 20 config entries of primitive values.
- **A component registry decides what exists** (`catalog.py`): type, category, configurable fields with units,
  ranges and defaults, whether the type is `simulated`, and the allowed connections. Behaviour is never inferred
  from display names. Names and educational text live in the frontend message catalogs keyed by `type`; components
  with no simulation behaviour (DNS, message queue, background worker) are marked visual-only in the UI.
- **Validation is layered and server-side** (`validation.py`, `mission_rules.py`): structure and ids, known types,
  config ranges, allowed/duplicate/self connections, then warnings (disconnected nodes, no client, cycles, visual-only
  components) and mission rules. Problems are returned as `code` + `params`, never text, and translated in the
  frontend. Cycles are a warning because the contract allows them; the simulator is what rejects them (ADR 0005).
  Mission rules check requirements (a client, a server, a database, a path from client to database through a server),
  not one reference design.
- **Published schema:** `packages/contracts/architecture.schema.json` is generated from the models by
  `scripts/export_architecture_schema.py` (with the registry's types as the `type` enum). A test fails if the file
  is stale.
- **Versioning and storage:** a project has immutable versions in a JSON column, numbered per project with a unique
  `(project, version)` constraint. Saving a document identical to the latest version creates no new version; invalid
  documents are rejected with the last good version kept. Stored documents are validated again when read.
  A simulation run records the version it used.
- **Evolution policy:** a breaking change to the document needs a new `schema_version`, a compatibility reader or a
  data migration, and a new ADR.

## Alternatives considered
- **Persist React Flow's own state:** fastest, but couples storage and simulation to a UI library and its versions.
- **A plain JSON Schema as the source, generating Pydantic and TypeScript:** attractive, but adds a code generation
  toolchain; chose Pydantic as the source and generate only the published schema.
- **Preserve unknown fields:** friendlier to forward compatibility, but weakens validation; rejected until a
  versioning policy needs it.

## Consequences
- **The document types on the frontend are generated** from the published schema
  (`apps/web/scripts/generate-graph-types.mjs` with `json-schema-to-typescript`, output
  `src/lib/builder/graph.generated.ts`, `npm run generate:types`); a CI step (`npm run check:types`) fails when the
  committed file is stale, and `types.ts` only layers on top of it (`config` is made required, because the backend
  always returns it filled in). Chain: Pydantic models -> JSON Schema -> TypeScript. The HTTP API
  types come the same way from the app's OpenAPI document (`packages/contracts/openapi.json`, exported with
  `python scripts/export_openapi.py` in `apps/api`, kept fresh by a test; `apps/web/src/lib/api/schema.generated.ts`
  via `openapi-typescript`), and the per-area `types.ts` files are aliases of it. Response models therefore have to
  be precise: use `Literal` for closed sets and `json_schema_serialization_defaults_required` so fields with
  defaults are not optional in the published schema. The first generation found real drift (the scenario list
  returns `failure_count`, not `failed_components`; recommendation params can hold lists; `cache_hit_fraction` is
  never null). `Node.config` and `ConfigFieldOut.default` stay loosely typed in the API and are narrowed by hand.
- Versions are never pruned. Frequent autosave would grow the table; add a cap or pruning before enabling it.
- Adding a component means touching the registry, the message catalogs, the validation/simulation behaviour (or
  marking it visual-only) and the tests.
