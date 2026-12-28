# Agent Skills

A collection of portable [Agent Skills](https://agentskills.io/) for development
and operations. Each skill is a self-contained folder with instructions,
examples or tools, evaluation cases and its own release history.
[GPL-3.0-or-later](LICENSE).

## Quick start

For a client that discovers `.agents/skills/`, run the following from the
project where you want to use the skills. Check for existing installations first.

```bash
git clone https://github.com/tdesaules/skills.git /tmp/agent-skills
mkdir -p .agents/skills
cp -R /tmp/agent-skills/helm /tmp/agent-skills/container .agents/skills/
```

Reload skill discovery and try: “Review my Helm chart and the runtime images
it references.” Check the client trace to confirm which `SKILL.md` files loaded.
For other clients use their documented skill directory or register an external
path. Always install **whole skill folders**. A client without discovery can
read the instructions and resolve relative references directly.

## Available skills

| Skill | Scope |
| --- | --- |
| [chezmoi](chezmoi/SKILL.md) | Managed dotfiles, templates, scripts, preview/apply |
| [commit](commit/SKILL.md) | Proactive commits, required why-body, unpublished history, development pushes, CI, GitHub PRs and GitLab MRs through issue closure and branch cleanup; requires conventionalcommits |
| [conventionalcommits](conventionalcommits/SKILL.md) | Message types, scopes, breaking changes; no Git mutation |
| [container](container/SKILL.md) | OCI builds, Compose, Quadlet, runtime diagnosis |
| [devenv](devenv/SKILL.md) | QEMU/Fedora CoreOS via the .devenv Git submodule, local config.k, Task integration and VM lifecycle |
| [github-actions](github-actions/SKILL.md) | Separate CI/release/maintenance workflows, dedicated Docker actions, allowlisted runtime bases, GHCR releases |
| [helm](helm/SKILL.md) | Charts, values, templates, dependencies, releases |
| [pantavisor](pantavisor/SKILL.md) | Factory System + Core, post-install components, Ventuno OTA/recovery and independent image producers |
| [skill](skill/SKILL.md) | Portable skill authoring, validation, evaluation |
| [sortie](sortie/SKILL.md) | Sortie issue intake, workflow operations and delegated PR review, steering, merge and closure |
| [vllm](vllm/SKILL.md) | Model, quantization and image selection; annotated vLLM Docker and KServe serving configurations |

### Companion skills and policies

- Install `commit` with `conventionalcommits`. The first performs Git operations;
  the second defines message semantics.
- Install `container` alongside `helm` and `github-actions` for the
  [runtime allowlist](container/SKILL.md#produced-image-runtime-allowlist).
  The `tdesaules/github-actions` catalog also checks builders and external donors.
- `devenv` uses `container` for guest containers, `chezmoi` for managed host
  networking, and both commit skills for Git work.

The skills include project conventions, not universal platform requirements.
For example, the [GitHub Actions skill](github-actions/SKILL.md) describes the
shared action catalog. This repository pilots a [different release flow](docs/ci.md).

## Install a specific version

**From Git:** check out a catalog tag in the clone before copying folders.
For example, `git -C /tmp/agent-skills switch --detach 1.0.0` selects the
collection snapshot. The former `opencode/` layout is retired; point existing
registrations at the root folders and remove duplicate registrations.

**From GHCR:** after publication, find the skill's immutable reference in the
[GitHub Release](https://github.com/tdesaules/skills/releases). Use ORAS to
retrieve the archive in an empty directory. Example for Helm version `1.0.0`:

```bash
oras pull ghcr.io/tdesaules/skills/helm:1.0.0
tar -xzf helm-1.0.0.tar.gz
```

Replace `:1.0.0` with `@sha256:<digest>` from the release for a reproducible
install. Copy the extracted folder as above. See [OCI verification](docs/ci.md#identify-a-skill-in-ghcr).

## Versioning and releases

Each skill has its own `metadata.version`, `cliff.toml` and `CHANGELOG.md`.
A maintainer runs **release** on `main` without parameters. The workflow records
versions and changelogs in one commit and tags the entire catalog. The tag run
checks the collection, publishes changed skills via ORAS and creates one GitHub
Release. Repository-only fixes can advance the catalog without changing any
skill version. Missing packages are rebuilt from their original release sources.
No combined OCI archive is published.

A fix to Helm can move Helm from `1.2.0` to `1.2.1` and the catalog from `2.3.4`
to `2.3.5` without changing other skills. The largest change wins: patch for
`fix`/`perf`, minor for `feat` or an addition, major for breaking changes or a
removal. New skills start publishing at `1.0.0`. See the [catalog changelog](CHANGELOG.md)
and [CI and release procedure](docs/ci.md).

## Contribute

1. Read [AGENTS.md](AGENTS.md) and the [authoring guide](skill/SKILL.md).
   Skills live at `<name>/SKILL.md`; keep their references, scripts and evals
   inside that directory. Shared CI tools live in `tdesaules/github-actions`.
2. For a new skill, follow the [collection checklist](skill/SKILL.md#publishing-in-tdesaulesskills-only)
   and update the table above. Register its explicit job and both downstream
   gates in `development.yaml`. Leave subsequent versions to automation.
3. Use `type(scope): description` and explain why in the body. For example,
   `fix(helm): handle empty values` or `docs(readme): clarify installation`.
   Use the skill directory as scope. **Changed paths select releases**, so
   split independent changes; reserve `skills` for a coupled multi-skill edit.
4. Run the checks below. See [the evaluation guide](docs/evaluation.md) for
   fresh-session comparisons. Files under `evals/` specify cases, not results.

### Validate locally

From the repository root with Python 3.10+ and [uv](https://docs.astral.sh/uv/):

```bash
uv run skill/scripts/validate.py ./helm
uv run skill/scripts/validate.py --collection .
uv run --with PyYAML==6.0.3 python tests/run.py
```

The first two commands check portable format and links for one or all skills.
See [CI](docs/ci.md#local-reproduction) for the central validator covering
release files, evaluations and repository links, and for release integration tests.

The official [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref)
validator can also check each folder with `skills-ref validate ./helm`.
For the exact upstream revision used in this review:

```bash
uvx --from 'git+https://github.com/agentskills/agentskills.git@83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref' skills-ref validate ./helm
```

This upstream installation requires Python 3.11+, Git, and initial network access.
