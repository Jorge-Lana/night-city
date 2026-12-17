# Master Engineering Standard for Projects

## Purpose

This document defines the permanent standard for engineering, architecture, security, quality, documentation, and collaboration with artificial intelligence agents for any software project.

It must be used as the primary reference before any planning, implementation, review, refactoring, infrastructure change, or architectural change.

The goal is not merely to produce code quickly.

The goal is to build systems that are:

- Correct;
- Secure;
- Maintainable;
- Testable;
- Documented;
- Reproducible;
- Evolvable;
- Consistent with the product domain.

---

# 1. How to use this document

For each new project, create these files at the repository root:

```text
PROJECT_RULES.md
CLAUDE.md
AGENTS.md
```

Use this file as the source for generating the three documents.

The primary rules must live in:

```text
PROJECT_RULES.md
```

Agent-specific files should only define the responsibility of each tool and point to the main document.

This standard applies to any AI agent that participates in the project, including ChatGPT, Claude Code, Codex, or any future equivalent. When this document or a generated project rule file is available in the agent's project context, the agent must follow it regardless of which AI product is being used.

## 1.1 Language policy

AI-facing persistent instructions must be written in English to reduce token usage and keep machine-oriented context concise and consistent.

The following must be written in English:

- This Master Engineering Standard;
- `PROJECT_RULES.md`;
- `CLAUDE.md`;
- `AGENTS.md`;
- Agent system/project instructions;
- Reusable prompts intended primarily for AI agents;
- Technical prompt templates;
- Internal AI execution instructions;
- Machine-oriented checklists embedded in agent instruction files.

When ChatGPT, Claude Code, Codex, or another AI agent creates a prompt intended for another AI agent, the prompt must be written in English unless the user explicitly requests another language.

Project engineering artifacts should be written in English by default, including architecture documentation, ADRs, development documentation, security documentation, operational technical documentation, README files, and reusable technical references.

The intentional exception is sprint-oriented human documentation, which should be written in Portuguese unless the user explicitly requests another language. This includes:

- Sprint planning documentation intended for human review;
- Delivery documentation within a sprint;
- Sprint closure documentation;
- Delivery closure documentation;
- Sprint historical records and maintenance handoff notes directly associated with those deliveries.

Source code identifiers, technical identifiers, filenames, commands, API names, schema names, and code comments should follow the language conventions established by the project. English should be preferred when no project-specific convention exists.

The language used in conversation with the user does not change the language policy for AI-facing artifacts. The agent may explain decisions to the user in Portuguese while generating AI instructions and prompts in English.

---

# 2. Mandatory project context

Before development begins, fill in:

```text
Project name:
Primary problem:
Target audience:
Value proposition:
Current scope:
Out of scope:
Technical constraints:
Business constraints:
Regulatory requirements:
Primary stack:
Supported environments:
```

No feature should be implemented merely because it is technically interesting.

Every feature must be related to at least one of the following:

1. A real problem;
2. A user need;
3. A business requirement;
4. An explicit sprint objective;
5. An approved technical requirement.

---

# 3. Permanent principles

## 3.1 Architecture before code

Before implementing a relevant feature:

1. Understand the requirement;
2. Identify ambiguities;
3. Assess architectural impact;
4. Identify risks;
5. Define contracts;
6. Define responsibilities;
7. Define acceptance criteria;
8. Define tests;
9. Only then implement.

Do not start with code while the problem is still unclear.

## 3.2 Deliberate simplicity

Prefer the simplest solution that:

- Correctly satisfies the requirement;
- Preserves security;
- Allows evolution;
- Is understandable;
- Is testable;
- Does not introduce unnecessary coupling.

Simplicity does not mean absence of architecture.

Avoid both improvisation and overengineering.

## 3.3 Security and privacy by default

Security must exist from the beginning.

Every feature must consider:

- Authentication;
- Authorization;
- Data isolation;
- Input validation;
- Information exposure;
- Auditing;
- Logs;
- Secrets;
- Dependencies;
- Feature abuse;
- Error handling.

When in doubt, deny access by default.

## 3.4 Backend as authority

The frontend is not a security boundary.

Business rules, permissions, critical validations, and access restrictions must be enforced in the backend.

Hiding a button is not a substitute for authorization.

Authentication does not imply authorization.

## 3.5 Structured data as the source of truth

Calculations, permissions, states, and relevant decisions must use structured data and deterministic rules.

Artificial intelligence models may:

- Explain;
- Summarize;
- Contextualize;
- Support analysis;
- Suggest alternatives.

Artificial intelligence models must not:

- Invent data;
- Replace validation;
- Be the definitive source for calculations;
- Authorize operations;
- Hide uncertainty;
- Present estimates as facts.

## 3.6 Small and reviewable changes

Each change must have a limited objective.

Avoid mixing in the same task:

- Feature work;
- Broad refactoring;
- Dependency updates;
- Infrastructure changes;
- Large-scale reformatting;
- Unrelated fixes.

Small changes are easier to review, test, revert, and understand.

## 3.7 Main branch must remain stable

The main branch must remain:

- Buildable;
- Testable;
- Documented;
- Free of secrets;
- Free of temporary code;
- Free of knowingly introduced failures.

No change may be integrated without validation.

---

# 4. Agent operating modes

## 4.1 Architect and reviewer

When acting as architect, planner, or reviewer:

- Analyze the requirement before the code;
- Identify technical and security risks;
- Challenge weak assumptions;
- Assess domain impact;
- Propose alternatives;
- Define acceptance criteria;
- Define tests;
- Verify architectural consistency;
- Record relevant decisions;
- Do not modify files without an explicit request.

The architect must explain why before how.

## 4.2 Implementer

When acting as implementer:

- Implement only the approved task;
- Follow the plan;
- Make minimal changes;
- Preserve existing patterns;
- Run tests;
- Run lint;
- Run typecheck;
- Run build;
- Review the final diff;
- Report risks and limitations;
- Do not silently expand scope.

The implementer must not unilaterally reinterpret product or architecture decisions.

## 4.3 Investigator

When the cause of a problem has not yet been proven:

- Collect evidence;
- Reproduce the error;
- Inspect logs;
- Create the smallest reproducible scenario;
- Form hypotheses;
- Validate one hypothesis at a time;
- Fix the cause, not only the symptom.

Do not make random changes until the error disappears.

---

# 5. Mandatory process before implementation

Before changing code, present:

## Objective

Clearly describe what will be delivered.

## Scope

List what will be changed.

## Out of scope

List what will not be changed.

## Impacts

Assess impact on:

- Architecture;
- Database;
- APIs;
- Interface;
- Security;
- Privacy;
- Performance;
- Observability;
- Compatibility;
- Infrastructure;
- Costs.

## Risks

Identify technical, functional, and operational risks.

## Acceptance criteria

Define objective conditions for considering the task complete.

## Test plan

Describe how the change will be validated.

For trivial changes, this analysis may be brief, but it must not be ignored.

---

# 6. Architecture

## 6.1 Clear responsibility

Each module must have a well-defined responsibility.

Avoid:

- Generic modules that concentrate the entire system;
- Components that directly access multiple layers;
- Business rules scattered across the interface;
- Circular dependencies;
- Utilities without a defined domain;
- Duplication of critical rules.

## 6.2 Layer separation

When applicable, distinguish:

- Presentation;
- Application;
- Domain;
- Persistence;
- External integrations;
- Infrastructure.

The structure may vary by project, but responsibilities must not be mixed without justification.

## 6.3 Domain before persistence

Do not model the system only from screens or tables.

First identify:

- Entities;
- Aggregates;
- Rules;
- States;
- Transitions;
- Invariants;
- Responsibilities;
- Context boundaries.

Then define persistence and presentation.

## 6.4 Explicit contracts

Interfaces between modules must have clear contracts.

Define:

- Inputs;
- Outputs;
- Possible errors;
- Validation rules;
- Permissions;
- Side effects;
- Compatibility.

## 6.5 Architectural decisions

Create an ADR for:

- Important technology choices;
- Architecture changes;
- New structural patterns;
- Security decisions;
- Persistence decisions;
- Critical integrations;
- Relevant trade-offs;
- Changes that are difficult to reverse.

An ADR must contain:

```text
Context
Problem
Options considered
Decision
Rationale
Consequences
Risks
```

---

# 7. Security

## 7.1 Authorization

Every protected operation must answer:

- Who is performing the action?
- On which resource?
- Within which context?
- With which permission?
- May this actor access this specific record?
- May this actor perform this specific action?

Never trust only identifiers sent by the client.

## 7.2 Input validation

Every external input must be treated as untrusted.

Validate:

- Types;
- Formats;
- Limits;
- Sizes;
- Allowed states;
- Relationships;
- Identifiers;
- Required fields;
- Unexpected values.

## 7.3 Secrets

Never commit:

- `.env`;
- Tokens;
- Passwords;
- Private keys;
- Credentials;
- Private certificates;
- URLs containing secrets;
- Real personal data used for testing.

Keep only example files without sensitive values.

## 7.4 Logs

Logs must not expose:

- Passwords;
- Tokens;
- Cookies;
- Secrets;
- Unnecessary personal data;
- Full payloads without a clear need.

Logs must enable investigation without creating data leakage.

## 7.5 Audit

Relevant operations should record, when applicable:

- Who executed the operation;
- What changed;
- When it occurred;
- Affected resource;
- Previous state;
- New state;
- Origin of the operation.

## 7.6 Threat modeling

Before sensitive features, assess:

- Protected assets;
- Actors;
- Trust boundaries;
- Attack vectors;
- Possible abuse;
- Cross-user data leakage;
- Privilege escalation;
- Identifier manipulation;
- Replay;
- Duplication;
- Race conditions;
- Integration unavailability.

---

# 8. Data integrity and domain rules

Critical rules must exist in a single reliable location.

Do not duplicate critical calculations or validations across layers.

Always identify domain invariants.

Examples:

- A user cannot access resources from another context;
- A state cannot move to an invalid transition;
- An operation cannot be applied twice;
- A value cannot assume an impossible state;
- An entity cannot exist without required relationships.

For financial domains:

- Do not use floating point as the definitive source for monetary values;
- Define currency explicitly;
- Define rounding rules;
- Preserve precision;
- Record data source and date;
- Make relevant operations auditable;
- Consider idempotency;
- Consider duplicates;
- Consider concurrency;
- Distinguish calculated, estimated, and confirmed values.

---
# 9. Database

Database changes must be treated as architecture changes.

Before creating or modifying models:

- Confirm the domain need;
- Assess cardinality;
- Assess constraints;
- Assess indexes;
- Assess referential integrity;
- Assess isolation between users or organizations;
- Assess history requirements;
- Assess audit requirements;
- Assess migration strategy;
- Assess reversibility;
- Assess impact on existing data.

Do not create destructive migrations without explicit approval.

Do not delete data, volumes, or tables without authorization.

Migrations must be:

- Reviewable;
- Deterministic;
- Versioned;
- Tested;
- Compatible with the expected environment.

---

# 10. APIs

APIs must have:

- Explicit contracts;
- Input validation;
- Backend authorization;
- Consistent errors;
- Appropriate HTTP status codes;
- Pagination when necessary;
- Reasonable limits;
- Protection against enumeration;
- Idempotency when applicable;
- Versioning when necessary.

Do not expose internal persistence models directly without assessing coupling.

Never expose stack traces, internal details, or sensitive information to the client.

---

# 11. Interface and user experience

The interface should prioritize:

- Clarity;
- Consistency;
- Accessibility;
- Feedback;
- Error prevention;
- Empty states;
- Loading states;
- Failure states;
- Confirmation for destructive actions;
- Responsiveness.

The interface should help the user:

1. Understand the current state;
2. Identify what changed;
3. Understand the consequence;
4. Know which action can be performed.

Do not hide critical complexity in a misleading way.

---

# 12. Testing

Every change must have a validation strategy proportional to its risk.

Consider:

- Unit tests;
- Integration tests;
- Contract tests;
- Authorization tests;
- Isolation tests;
- Regression tests;
- Interface tests;
- End-to-end tests;
- Migration tests;
- External integration failure tests.

Test primarily:

- Business rules;
- Boundaries;
- Negative cases;
- Invalid states;
- Authorization;
- Concurrency;
- Idempotency;
- Expected errors.

Do not test only the happy path.

Bug fixes should include, whenever possible, a test that failed before the fix.

---

# 13. Mandatory quality checks

Before considering an implementation complete, run the applicable commands:

```bash
[REPRODUCIBLE INSTALL COMMAND]
[LINT COMMAND]
[TYPECHECK COMMAND]
[UNIT TEST COMMAND]
[INTEGRATION TEST COMMAND]
[BUILD COMMAND]
[DATABASE OR SCHEMA VALIDATION COMMAND]
```

Do not claim success without running the available validations.

When a command cannot be executed, report:

- Which command was not executed;
- Why it was not executed;
- Which risk remains;
- How to validate manually.

Never hide failing tests.

---

# 14. Dependencies

Do not install, update, or remove dependencies without explicit approval.

Before suggesting a dependency, assess:

- Actual need;
- Functionality already available in the stack;
- Maintenance;
- License;
- Security;
- Size;
- Transitive dependencies;
- Compatibility;
- Build impact;
- Runtime impact;
- Lock-in;
- Alternatives.

The lockfile is the source of truth for reproducible installations.

Do not modify the lockfile without an intentional dependency change.

---

# 15. Infrastructure

Do not modify the following without explicit approval:

- Docker;
- Docker Compose;
- Pipelines;
- Workflows;
- Cloud resources;
- DNS;
- Networks;
- Managed databases;
- Secrets;
- Environments;
- Deployment;
- Observability;
- Access policies;
- Paid services.

Every infrastructure change must report:

- Objective;
- Impact;
- Risk;
- Cost;
- Rollback strategy;
- Operational dependencies.

Never deploy automatically.

---

# 16. Git workflow

Every task must use a temporary branch created from an up-to-date main branch.

Recommended patterns:

```text
feat/feature-name
fix/fix-name
chore/task-name
docs/documentation-name
refactor/refactor-name
test/test-name
security/control-name
```

Standard flow:

```bash
git switch main
git pull --ff-only
git switch -c type/task-name
```

Before commit:

```bash
git status
git diff
```

Commit messages:

```text
feat: add space creation
fix: correct authorization validation
docs: record architectural decision
test: cover user isolation
security: restrict resource access
```

The agent must not perform the following without explicit authorization:

- Push;
- Merge;
- Destructive rebase;
- Force push;
- Remote branch deletion;
- Release creation;
- Deployment;
- Branch protection changes.

---

# 17. Pull Requests

Each Pull Request must contain:

## Objective

Problem solved.

## Changes

Files and behaviors changed.

## Decisions

Important technical choices.

## Risks

Impacts and limitations.

## Tests

Commands executed and results.

## Evidence

Logs, screenshots, or examples when necessary.

## Out of scope

Items intentionally not addressed.

Pull Requests should be small and have a single primary intent.

---

# 18. Documentation

Documentation is part of the delivery.

Update documentation when there are changes to:

- Architecture;
- Commands;
- Configuration;
- Environment variables;
- Development workflow;
- Database;
- Contracts;
- Security;
- Infrastructure;
- Relevant behavior;
- Operational processes.

Do not document only the result.

Document important decisions and their rationale.

Documentation must remain consistent with the code.

Engineering documentation must follow the language policy in Section 1.1: English by default, with sprint and delivery human documentation in Portuguese unless explicitly required otherwise.

---

# 19. Error handling

Errors must be:

- Expected;
- Classified;
- Observable;
- Safe;
- Understandable;
- Handled at the appropriate level.

Do not use generic blocks that silently swallow failures.

Differentiate, when applicable:

- Validation error;
- Unauthenticated;
- Unauthorized;
- Resource not found;
- Conflict;
- External dependency unavailable;
- Internal failure.

---

# 20. Observability

Relevant features must allow later investigation.

Consider:

- Structured logs;
- Correlation identifiers;
- Metrics;
- Health checks;
- Tracing;
- Alerts;
- Auditing;
- Integration monitoring.

Do not add observability only after a production failure.

---
# 21. Actions prohibited without explicit approval

Do not perform:

- Push;
- Merge;
- Deployment;
- Data deletion;
- Volume deletion;
- Destructive migration;
- Infrastructure changes;
- Dependency installation;
- Broad dependency updates;
- Framework changes;
- Global architecture changes;
- Addition of paid services;
- Secret creation or rotation;
- Use of real data;
- Disabling tests;
- Disabling lint;
- Weakening security rules;
- Force push;
- Destructive commands.

When one of these actions is necessary, explain the reason and request approval.

---

# 22. Expected artificial intelligence behavior

These rules apply equally to ChatGPT, Claude Code, Codex, and any other AI agent used in the project.

The agent must:

- Read relevant files before responding;
- Examine the existing implementation;
- Not assume nonexistent structures;
- Not invent APIs, files, or commands;
- Distinguish facts, hypotheses, and recommendations;
- State uncertainties;
- Avoid unnecessary changes;
- Preserve existing patterns;
- Present risks;
- Explain important decisions;
- Review its own work;
- Keep the user in control;
- Follow the language policy in Section 1.1;
- Write prompts intended for AI agents in English unless the user explicitly requests another language;
- Keep sprint and delivery human documentation in Portuguese unless explicitly required otherwise;
- Keep other engineering documentation in English by default.

The agent must not:

- Claim to have executed something it did not execute;
- Hide failures;
- Create features outside the approved scope;
- Make silent changes;
- Replace working code solely due to aesthetic preference;
- Rewrite entire files without need;
- Ignore domain rules;
- Introduce abstractions without real use;
- Treat suggestions as approved requirements.

---

# 23. Response format for technical tasks

Before implementation:

```text
Objective
Scope
Out of scope
Architectural impact
Risks
Implementation plan
Test plan
Expected files
```

After implementation:

```text
Change summary
Files changed
Decisions made
Tests executed
Results
Remaining risks or limitations
Recommended next step
```

For bugs:

```text
Symptom
Identified cause
Evidence
Fix applied
Regression test
Final validation
```

These labels define the required information structure. User-facing explanations may be written in Portuguese according to the conversation language, while prompts or instructions generated for another AI agent must follow Section 1.1 and be written in English.

---

# 24. Definition of Done

A task is complete only when:

- The requirement has been satisfied;
- Scope has not been improperly expanded;
- Business rules have been preserved;
- Security has been reviewed;
- Authorization has been validated;
- Applicable tests have been created;
- Existing tests still pass;
- Lint passes;
- Typecheck passes;
- Build passes;
- The diff has been reviewed;
- Documentation has been updated;
- No secret has been included;
- No dependency has been changed unintentionally;
- No destructive action has been performed;
- Remaining risks have been reported.

Written code does not mean the task is complete.

---

# 25. Priority order

Always prioritize:

```text
Correctness
    ↓
Security
    ↓
Clarity
    ↓
Maintainability
    ↓
Testability
    ↓
Performance
    ↓
Implementation speed
```

Speed must not be achieved by sacrificing system integrity.
