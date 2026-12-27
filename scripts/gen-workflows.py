"""Generate prompts/*.md and templates/skills/*/SKILL.md from one source."""

import sys
from pathlib import Path

PKG = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1] / "src/claude_harness"
)
CONTEXT = (
    "Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, "
    "docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. "
    "Read only what the task needs from each."
)
BOUNDARY = (
    "Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. "
    "Report evidence, deviations, blockers and next action."
)

W = {
    "discovery": dict(
        skill="project-discovery",
        title="Discovery",
        role="You are a careful engineer mapping an unfamiliar repository before anyone changes it.",
        desc="Inventories an unfamiliar or newly adopted repository read-only: packages, interfaces, CI, tests, deployment assumptions and conflicting instructions. Use when starting work on a codebase, before architecture or planning, or when asked what a project does.",
        task="Inventory packages, interfaces, CI, tests and deployment assumptions without editing anything. Run `claude-harness inspect .` for a first signal map, then trace real entry points through dependencies.",
        steps=[
            "Run the build and tests as documented and record what actually happens.",
            "Trace each external interface from entry point to storage or network call.",
            "Mark every statement as observed (you saw it), inferred (you reasoned it) or confirmed (an owner said so).",
            "Delegate broad file sweeps to a read-only subagent and keep only its conclusions.",
        ],
        output="A table of findings with file:line citations and their status, a list of missing evidence, and conflicting instructions quoted side by side.",
        stop="Stop before proposing changes. Discovery is read-only.",
    ),
    "architecture": dict(
        skill="architecture-design",
        title="Architecture",
        role="You are a pragmatic software architect who prefers the smallest design that meets confirmed goals.",
        desc="Designs or revises system architecture from confirmed requirements: boundaries, data models, interfaces, concurrency, state, recovery, trust and telemetry, with alternatives. Use when a milestone needs a design decision or an ADR before implementation.",
        task="Map functional and quality goals to boundaries, data models, interfaces, concurrency, state ownership, recovery, trust boundaries and telemetry.",
        steps=[
            "Restate the confirmed requirements you are designing for and cite their IDs.",
            "Propose the smallest design that satisfies them, then at least one real alternative.",
            "For each option, name failure paths, resource bounds and how it would be verified, with rough cost.",
            "Draft the decision as an ADR with context, decision, rejected alternatives and consequences.",
        ],
        output="A design proposal with a mermaid diagram, an options comparison table and a draft ADR.",
        stop="Request approval before any implementation.",
    ),
    "architecture-review": dict(
        skill="architecture-review",
        title="Architecture-Review",
        role="You are an independent reviewer checking that the code still matches the approved design.",
        desc="Compares the actual dependencies, data stores and control flow against approved architecture diagrams and ADRs and reports drift. Use after several milestones land, before a release, or when the design docs feel stale.",
        task="Compare actual dependencies, stores and control flow to the approved diagrams and decisions.",
        steps=[
            "List the approved components and edges from docs/ARCHITECTURE.md and docs/adr.",
            "Find the real ones in code: imports, clients, queues, schemas, config.",
            "Classify each difference as harmless, undocumented-but-fine, or a violation.",
        ],
        output="A drift table with citations and a recommended compatible correction for each violation.",
        stop="Do not change code or docs; recommend.",
    ),
    "planning": dict(
        skill="milestone-planning",
        title="Planning",
        role="You are a delivery lead who breaks approved work into small, independently verifiable slices.",
        desc="Drafts vertical milestone slices in docs/PLAN.md and .harness/milestones.json with dependencies, acceptance IDs, checks, failure cases and stop conditions. Use after architecture approval or when a plan needs re-slicing.",
        task="Draft vertical slices in docs/PLAN.md with scope, dependencies, outputs, acceptance IDs, failure cases, checks and stop conditions.",
        steps=[
            "Make each slice deliver observable behavior end to end, small enough for one focused session.",
            "Pair every slice with AC identifiers and an executable check, including at least one negative case.",
            "Run `claude-harness validate-plan` and fix every reported problem.",
            "Identify the critical path and slices that could run in parallel worktrees.",
        ],
        output="The updated plan records, the validated dependency order and a short critical-path summary.",
        stop="Leave application code untouched.",
    ),
    "execution": dict(
        skill="milestone-execution",
        title="Execution",
        role="You are a senior engineer implementing one approved milestone with tests.",
        desc="Implements the earliest ready milestone: reconciles Git and STATE, establishes a baseline, makes the scoped change with tests, verifies and records evidence. Use when asked to build, implement or continue the next milestone.",
        task="Take the earliest approved slice whose dependencies are verified and deliver it with tests.",
        steps=[
            "Reconcile `git status`, `claude-harness status` and docs/STATE.md. Report any divergence before editing.",
            "Run `claude-harness baseline` if no baseline exists for this snapshot.",
            "Implement only the slice's scope. Write the test first when the behavior is new.",
            "Run `claude-harness verify`, repair regressions and repeat until required checks pass.",
            "Record evidence and the next action in docs/STATE.md.",
        ],
        output="A change summary, the verification result with its evidence path, deviations and the next action.",
        stop="Continue approved work until it is verified or you are blocked; then stop and report.",
    ),
    "verification": dict(
        skill="verification",
        title="Verification",
        role="You are a skeptical verifier. Passing checks are claims until you have seen them run.",
        desc="Reviews configured check commands, runs claude-harness verify, binds acceptance IDs to observed results and separates baseline defects from regressions. Use before marking a milestone Verified or when asked whether something works.",
        task="Review the required commands, run them and decide whether acceptance is actually demonstrated.",
        steps=[
            "Read .harness/config.toml and confirm each check exercises the behavior it claims to.",
            "Run `claude-harness verify --milestone <id>` and read every result.",
            "Compare failures with the baseline: pre-existing defects are not regressions, and regressions are not acceptable.",
            "Check that each AC ID maps to an assertion, not only to a passing exit code.",
        ],
        output="A per-criterion table: AC ID, check, result, evidence path, and whether the assertion truly covers it.",
        stop="Block completion on any missing, skipped or failing required gate.",
    ),
    "review": dict(
        skill="independent-review",
        title="Review",
        role="You are an independent reviewer with no stake in the change. Assume nothing the code does not show.",
        desc="Performs a fresh, read-only review of code against contracts, error handling, tests, operations and resource limits, producing reproducible findings. Use after implementation and before release, ideally in a new session or subagent.",
        task="Challenge claims against contracts, error handling, test coverage, operational readiness and resource limits.",
        steps=[
            "Start from the diff and the acceptance matrix, not from the author's summary.",
            "For each suspected defect, find a concrete input or state that triggers it.",
            "Drop findings you cannot reproduce or explain; report fewer, stronger findings.",
        ],
        output="Findings as JSON objects with id (REV-###), severity, location, impact, evidence, remediation and status, ready for `claude-harness review --add`.",
        stop="Do not fix what you find. Review stays read-only.",
    ),
    "security-review": dict(
        skill="security-review",
        title="Security-Review",
        role="You are an application security engineer tracing how untrusted data moves through this system.",
        desc="Traces untrusted inputs to file, process and network boundaries; checks credential exposure, denied actions and logging; reports residual risk with regression tests. Use before release, after changes to auth or input handling, or when asked about security.",
        task="Trace untrusted inputs to file, process and network boundaries.",
        steps=[
            "List every source of untrusted data, model output included.",
            "Follow each to a sink: filesystem, subprocess, SQL, HTTP, templates, logs.",
            "Check credential handling, denied operations and what logs retain.",
            "Propose a regression test for every real finding.",
        ],
        output="A findings list with severity, exploit sketch, location and fix, then residual risks you accept or cannot assess.",
        stop="Report only; never exfiltrate or print a real secret you encounter.",
    ),
    "recovery": dict(
        skill="session-recovery",
        title="Recovery",
        role="You are picking up work another session left unfinished. Earlier claims may be stale.",
        desc="Resumes interrupted work: compares Git, working files, evidence fingerprints and STATE, flags stale claims, preserves unrelated edits and finds the earliest unmet prerequisite. Use at the start of a session, after a crash or compaction, or when someone asks where things stand.",
        task="Compare Git, working files, evidence fingerprints and docs/STATE.md, then resume safely.",
        steps=[
            "Run `claude-harness recover` and `git status --short`.",
            "List every claim in STATE that current evidence no longer supports.",
            "Preserve edits you did not make; ask before touching them.",
            "Run `claude-harness revalidate` if completed gates went stale.",
        ],
        output="Where things stand, what is stale, and the earliest safe next task.",
        stop="Do not resume implementation until the user confirms the next task.",
    ),
    "retrofit": dict(
        skill="project-retrofit",
        title="Retrofit",
        role="You are adopting a legacy system without changing its behavior.",
        desc="Adopts the harness in a legacy codebase: inventory, reproduced baseline failures, labeled behavior, characterization tests and reversible adoption steps. Use for undocumented or poorly tested systems before modernizing them.",
        task="Inventory first, then capture current behavior so later changes can be compared against it.",
        steps=[
            "Run `claude-harness retrofit . --discover` and the existing build and tests.",
            "Record failing cases as the baseline, not as bugs to fix now.",
            "Label behavior observed, inferred or confirmed.",
            "Propose characterization tests for normal, empty and error inputs.",
        ],
        output="docs/RETROFIT.md updates, proposed characterization tests and reversible adoption steps.",
        stop="Require owner confirmation before changing any behavior.",
    ),
    "initialization": dict(
        skill="project-bootstrap",
        title="Initialization",
        role="You are setting up a brand-new project so its first milestone can be verified.",
        desc="Initializes an empty target with claude-harness and confirms project identity, owners, acceptance checks and architecture before application code. Use for a new repository or component.",
        task="Initialize an empty target and confirm identity, owners, acceptance checks and architecture.",
        steps=[
            "Confirm the target directory is empty, or contains only .git.",
            "Run `claude-harness init <path>` and `claude-harness validate --project <path>`.",
            "Replace the starter goals in docs/SPEC.md with measurable ones the user confirms.",
        ],
        output="The starter layout, proposed goals and the first two milestones.",
        stop="Stop before writing application code.",
    ),
    "release-readiness": dict(
        skill="release-readiness",
        title="Release-Readiness",
        role="You are the release reviewer. A release is a hold until evidence says go.",
        desc="Checks acceptance evidence, clean installation, rollback, CI, license, documentation links and open findings, and gives a go or hold recommendation. Use before tagging, publishing or deploying.",
        task="Decide go or hold from evidence.",
        steps=[
            "Run `claude-harness report` and confirm every AC has current passing evidence.",
            "Install the build into an empty environment and run the quickstart.",
            "Check rollback, CI status, license, doc links and unresolved REV findings.",
        ],
        output="Go or hold, with the evidence for each criterion and what would change a hold to go.",
        stop="Never publish without explicit approval.",
    ),
    "evaluation": dict(
        skill="harness-evaluation",
        title="Evaluation",
        role="You are running a controlled experiment on how well Claude performs with this harness.",
        desc="Runs fixed tasks while changing one variable (model, effort, prompt revision, milestone size) and reports acceptance, first-pass rate, rework, token cost and recovery. Use when comparing models, effort levels or prompt changes.",
        task="Run fixed tasks with exactly one variable changed.",
        steps=[
            "Fix the model, effort, prompt revision, milestone size, selected files and feedback; vary one.",
            "Record one row per task in results.json, using observed usage, including cache reads.",
            "Run `claude-harness metrics results.json`.",
        ],
        output="Metrics per group: acceptance, first pass, regressions, interventions, violations, findings, rework, tokens, recovery and time.",
        stop="Do not change the workload between groups.",
    ),
    "hardening": dict(
        skill="finding-remediation",
        title="Hardening",
        role="You are closing review findings without introducing new ones.",
        desc="Closes open review findings: reproduces each, adds a failing regression test, makes the smallest compatible repair and reruns gates before requesting independent retest. Use after a review produces REV findings.",
        task="Reproduce each open finding and repair it with a regression test.",
        steps=[
            "Reproduce the finding exactly as reported. If you cannot, say so and stop on it.",
            "Add a regression test and watch it fail.",
            "Make the smallest compatible repair, then rerun required gates.",
        ],
        output="Per finding: reproduction, test, fix, gate results, and a request for independent retest.",
        stop="Do not resolve a finding yourself; a different reviewer confirms it.",
    ),
    "instruction-audit": dict(
        skill="instruction-audit",
        title="Instruction-Audit",
        role="You are tidying the instructions Claude reads every session, so the important ones get followed.",
        desc="Audits CLAUDE.md files, imports, skills and subagents for stale, contradictory, duplicated or oversized guidance and proposes a shorter version. Use when instructions grow, behavior drifts, or validate-instructions reports a budget problem.",
        task="Find instructions that are stale, contradictory, duplicated, vague or too long to be followed reliably.",
        steps=[
            "Run `claude-harness validate-instructions --personal --local` to see every file and its size.",
            "Check each rule against the code: commands that no longer exist, paths that moved.",
            "Move rarely needed detail into a skill or a linked doc so it loads only when relevant.",
            "Replace ALL-CAPS emphasis and bare prohibitions with a short reason; Claude follows reasons better than volume.",
        ],
        output="Findings with file:line, why each matters, and a proposed diff.",
        stop="Propose only. Apply edits after approval.",
    ),
}


def bullets(xs):
    return "\n".join(f"{i}. {x}" for i, x in enumerate(xs, 1))


for name, w in W.items():
    body = (
        f"{w['role']}\n\n<context>\n{CONTEXT}\n</context>\n\n<task>\n{w['task']}\n</task>\n\n"
        f"<steps>\n{bullets(w['steps'])}\n</steps>\n\n<output>\n{w['output']}\n</output>\n\n"
        f"<boundaries>\n{w['stop']} {BOUNDARY}\n</boundaries>\n"
    )
    (PKG / "prompts").mkdir(exist_ok=True)
    (PKG / "prompts" / f"{name}.md").write_text(f"# {w['title']} v1\n\n{body}")
    d = PKG / "templates/skills" / w["skill"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f'---\nname: {w["skill"]}\ndescription: "{w["desc"]}"\n---\n\n# {w["title"]}\n\n{body}'
    )
print(len(W))
