---
name: bis-crawler-engineering
description: Apply the BIS Crawler's modular, evidence-first Python engineering practices when creating or modifying BIS Platform Backend or BIS-Crawler code. Do not apply to unrelated repositories or ordinary prose work.
---

# Bis Crawler Engineering

Build the smallest complete change that fits the existing product model. Prefer clear domain boundaries and explicit behavior over speculative abstractions, placeholder files, or generic utility layers.

## Before changing code

- Inspect the current repository structure, relevant files, Git status, and existing conventions.
- Preserve unrelated user changes.
- Identify the smallest vertical slice required by the request.
- Do not add dependencies, services, folders, configuration, tests, commits, or pushes unless the request or an existing project convention requires them.

## Backend layout

For BIS Platform Backend, the user explicitly requires `app/routers`, `app/controllers`, `app/handlers`, `app/config`, and `app/utils`. This requirement takes precedence over the crawler package layout below. Routers declare HTTP routes; controllers coordinate requests; handlers own database I/O; config owns settings; utils holds focused security and timestamp functions. Keep modules named for their responsibility.

Sources and client topics are editable Cosmos configuration. Client monitoring context and world evidence are crawler-generated records exposed for reading. Allow multiple accounts with case-insensitive unique emails. All authenticated users share the configured installation's data and editing permissions; user-specific tenants and roles are not implemented. SQLite stores platform accounts only; scheduled run history comes from Cosmos `bis_pipeline_runs` and is tenant-scoped. The crawler is independently deployed and scheduled daily outside this backend. Do not add crawl triggers, subprocesses, queues, or scheduling to the backend unless the user requests them. The current crawler shares sources, clients and topics globally within its configured database; tenant world records must be filtered by server-configured tenant ID.

## Product boundaries

Keep the source packages organised around these five capabilities:

- `sources`: monitored source records, captured source documents, and provenance.
- `scraping`: scrape targets, HTTP or browser acquisition, content extraction, and change tracking.
- `clients`: Company, client profiles, business context, and client exposure.
- `world_state`: observed facts, world developments, event episodes, state changes, event relationships, and continuous monitoring.
- `intelligence`: relevance assessments, implications, transmission paths, outlook hypotheses, evidence tracing, and briefings.

Do not introduce generic top-level layers such as `domain`, `application`, `infrastructure`, `services`, `utils`, `helpers`, or `common` unless a concrete requirement demonstrates that they are necessary. Subdirectories should describe a specific responsibility, such as `resource_acquisition`, `event_timeline`, or `evidence_tracing`.

## Evidence and analysis model

Keep facts, interpretations, and predictions as separate objects and separate stages:

```text
SourceDocument
    → ObservedFact
        → WorldDevelopment
            → RelevanceAssessment
                → AnalyticalImplication
                    → OutlookHypothesis
```

- `SourceDocument` records external material.
- `ObservedFact` records what the material directly supports.
- `WorldDevelopment` represents a normalised development in the world state.
- `RelevanceAssessment` explains who or what the development matters to.
- `AnalyticalImplication` explains what may follow.
- `OutlookHypothesis` describes a possible future state and its confirmation signals.

Every analytical conclusion must reference one or more preceding developments, observed facts, or source documents. Never present generated interpretation as an observed fact.

## Python design rules

- Use object-oriented design with cohesive classes that own related state and behavior.
- Give each class one clear responsibility.
- Make each function or method perform one task; split orchestration from transformation, validation, persistence, and external I/O.
- Use descriptive nouns and verbs. Prefer `ContinuousWorldMonitor` and `begin_monitoring_cycle` over `Manager` and `run`.
- Use type hints throughout. Prefer immutable `dataclass` value objects with `frozen=True` and `slots=True` where appropriate.
- Use timezone-aware UTC timestamps for persisted or cross-component events.
- Use protocols or narrow abstract boundaries for replaceable acquisition, storage, and intelligence providers.
- Keep external I/O in adapters. Domain objects must not directly call HTTP clients, browsers, databases, environment variables, or model providers.
- Validate data at boundaries and make invalid states difficult to construct.
- Avoid `Any`, unstructured dictionaries, mutable default arguments, hidden global state, and side effects in constructors.
- Do not add comments that merely restate the code. Use names and small methods to make ordinary behavior clear.

## Anti-slop gate

Before finishing a change, confirm:

- every new file has a concrete responsibility;
- every new class is used or establishes a required boundary;
- no generic catch-all module was introduced;
- no duplicate representation of the same concept was created;
- observed data and generated analysis remain distinguishable;
- the change does not create an unrequested framework, worker system, queue, database, or provider integration;
- the implementation is complete enough for the requested behavior rather than a large collection of empty placeholders.

When a future integration needs a boundary but its implementation is intentionally deferred, add only the narrow interface required and state the limitation clearly.

## Verification and scope

- Run lightweight syntax and import verification after Python changes.
- Run configured formatting, linting, or type checks when available and relevant.
- Do not add tests unless requested; do not treat the absence of tests as permission to skip basic validation.
- Review the final diff for accidental files, unnecessary complexity, and unrelated changes.
- Do not commit, push, merge, or modify external systems unless explicitly requested.
