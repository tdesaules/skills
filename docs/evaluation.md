# Evaluation workflow

The `evals/evals.json` files contain behavioral prompts and labeled activation
queries each. GitHub Actions has eleven behavioral cases, including multi-workflow routing,
prepare/tag separation, maintenance isolation, qualification evidence and advisory
security failures and needs-based runtime selection. Pantavisor has three task
cases and six activation queries. Inline scenarios need no additional files unless the case explicitly
asks for a disposable fixture. Prepare those fixtures before running either arm;
give both arms identical copies. Record the resulting task prompt separately from
fixture setup instructions, especially for Git tests.

## Current status

Unless a skill-specific result is listed below, these initial cases have been
syntax-checked, not run as a model benchmark.
No activation rate or output-quality improvement is claimed. Structural validation
and validator unit tests are independent evidence described in the review report.

### Pantavisor smoke evaluation (2026-12-05)

OpenCode 2.4.1, `openai/gpt-6.2-astra`, fresh disposable checkout per prompt,
no physical device. Six activation queries, one run initially and two after
clarifying CLI prefixes. Completed `skill` tool calls showed 9/9 positive loads
and 0/9 Pantavisor loads on the three negative queries across those iterations.
This is a small trigger smoke test, not a held-out generalization estimate.

The three task prompts were also run with and without the project skill. The
final comparison restricted references to the exercise: a baseline in the
first iteration searched adjacent temporary directories and was excluded.

| Case | With skill (final answers reviewed) | Without skill |
| --- | --- | --- |
| Second-board factory | Chose fresh SSH identity, v2 base, signed images, read-only plan, p71 then p69 and a cold-boot check | Avoided cloning secrets; no project tooling or exact partition contract |
| Add k0s | Kept Core snapshot, checked all three NVMe identities, separated stage/reboot and re-read PVC via DNS | Kept SSH but suggested mounting under `/data/k0s`, missed the marker and node UID/PVC proof |
| New sensor component | Named simple ABI, schema-2 export, stage/run split and dedicated adapter boundary | Proposed an OCI/`pvr app add` flow rather than this repository's producer ABI |

Initial sample outputs used bare System subcommand names. The revised skill
distinguishes `python3 -m tools.pvbuild` on the workstation from `pvcontrol` in
Core; all three cases were rerun. These are response/activation observations,
not evidence that the evaluation agent flashed hardware.

### devenv template checks

The new `devenv` cases specify integration, path/identity failures, provisioning
diagnosis and platform/companion boundaries; model and activation runs are pending.
An initial bundled KCL recipe was rendered against qemu-dev-env commit
`c60632ccee08750adc5c6531efccfbaee9a06eae` with KCL 0.13.3 and Butane 0.29.0.
Linux/x86_64 and Darwin/aarch64 parameter sets passed strict Butane conversion and
assertions for identity, hardware, shared project path, users and mount units.
These were isolated render checks on Linux, not native boots: a module-local HOME
and dummy firmware option were necessary after the initial unmodified firmware
probe failed KCL's module-root filesystem restriction. Real-host compatibility
remains to be resolved; no VM readiness or behavioral improvement is claimed.
That standalone recipe was subsequently removed to follow the user's
`thales-genai-lab` pattern: Git submodule `.devenv`, local config.k initialized from
the upstream exemple.config.k, and root Task integration. The earlier render checks
do not qualify a target's adapted config.k; validate that configuration separately.

## Run a comparison

1. Snapshot the old skill from Git history and the new skill into separate test
   environments. Keep model/client/version/tool access and input fixtures identical.
   Ensure the normal installed copy does not contaminate either run.
2. Execute every behavioral prompt in fresh contexts against each version, or use
   no skill as the baseline. Use disposable repositories/home directories for
   mutable tasks. Never aim release fixtures at a real registry or cluster.
3. Save traces, diffs/artifacts, checks, and timing/token data where available under
   an external `<skill>-workspace/iteration-N/<case>/<configuration>/` directory.
4. Inspect outputs and turn expected_output into concrete assertions, each graded
   with PASS/FAIL and artifact/trace evidence. Retain human feedback and investigate
   both failures and unnecessary work. Do not grade only the agent's summary.
5. Revise underlying instructions and rerun affected cases plus passing regressions.
   Report actual pass counts, costs, unresolved failures, and skipped cases.

## Optimize activation separately

Run trigger_queries without forcing skill activation. Count success only when traces
show the expected loading/non-loading. Expand the six-query starter sets to about
20 realistic queries per skill before tuning: varied phrasing, implicit intent,
and strong near-misses. Fix a stratified 60/40 train/validation split and repeat
each query three times. Use train failures for changes; compare held-out validation
rates to select versions. Keep fresh final queries to check generalization.

The `commit` skill owns Git mutation; `conventionalcommits` owns message semantics.
A client may load both for a task that genuinely combines them. Assess each query
against its requested scope, not keyword overlap alone.

The commit workflow now requires loading conventionalcommits, proactive commits
for implementation work, and a why-body. Its fixtures must install both skills
except the explicit missing-companion case. GitHub Actions policy cases exercise
the user's catalog conventions, not just GitHub syntax; acceptance of another
abstraction in an unrelated repository is not permission to replace that contract.

See [the portable protocol](../skill/references/evaluation.md) for details and
[the official guide](https://agentskills.io/skill-creation/evaluating-skills).
