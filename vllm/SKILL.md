---
name: vllm
description: >-
  Use when configuring vLLM to serve a Hugging Face model: resolve the checkpoint,
  precision, frontend and compatible release, tune serving arguments, and produce
  a docker run command and KServe LLMInferenceService. Covers generation,
  embeddings and reranking on GPU or CPU; not model training, benchmarking,
  generic container builds or general Kubernetes administration.
license: GPL-3.0-or-later
metadata:
  version: "1.0.0"
---

# Configure vLLM serving

Produce a configuration for the user's checkpoint, workload
and frontend. The defaults below are the user's serving policy, not universal
vLLM recommendations. Answer in the user's language; write configuration
comments in English.

## Qualify the request

- Ask explicitly **“Which frontend: Python or Rust?”** unless already specified.
  Distinguish the API frontend from the engine, hardware backend and client SDK.
- Identify generation/chat, embedding or reranking. Use hardware details only
  when already supplied by the user or their manifest. Do not ask for the
  target hardware, its specifications, or a hardware validation. If details
  are absent, proceed with a documented recipe or upstream default and label
  its deployment assumptions; do not present example hardware as required.
  Ask for KServe version, namespace, backend TLS, model source (Hub or mounted
  snapshot), and needed modalities. Preserve supplied answers.
- For mixed chat/agent/RAG, propose 16 concurrent in-flight requests **per
  replica**, prompts from 2k to 128–256k, TTFT P99 < 5 s and TPOT P99 < 100
  ms/token. These are objectives, not guarantees or an HTTP admission limit.
  For pooling ask about request latency instead of token generation latency.
- Ask whether tool calling and reasoning are wanted. Enable speculative
  decoding **only on explicit request**, even if a recipe bundles a drafter.

## Establish the evidence at recommendation time

1. Inspect the [upstream repository](https://github.com/vllm-project/vllm),
   [latest stable release](https://github.com/vllm-project/vllm/releases/latest)
   (exclude drafts/prereleases), release notes and relevant source at its tag:
   model registry, parser, frontend flags, hardware kernels or loader. Compare
   recent changes on `main` to the tag. Search open issues by model aliases,
   architecture, version, frontend and requested features. Trace relevant fixes
   to **released tags**, not merely merged PRs. For a Mistral tool-call
   regression distinguish the user's last known working pin from a confirmed
   upstream affected range.
2. Consult the [guide](https://docs.vllm.ai/en/stable/),
   [API reference](https://docs.vllm.ai/en/stable/api/) and
   [CLI reference](https://docs.vllm.ai/en/stable/cli/). `stable` moves:
   cross-check the matching version and frontend. If inaccessible, state
   which source failed and use tagged docs/source; do not claim it was read.
3. Resolve the exact case-sensitive `publisher/model` on
   [Hugging Face](https://huggingface.co/models). Check publisher provenance,
   model card, revision, architecture, tokenizer/template, config, weight
   indexes and quantization metadata. Require the requested task, variant
   and actual support by the selected engine. Among equivalent matches prefer
   official releases, then recency, trending and downloads. Popular forks
   must not silently replace the requested checkpoint.
4. Report native weight precision and the exact alternative artifacts in the
   same repo (revision/subfolder if applicable), then separate official sibling
   repos from community conversions. If precision was not specified, **ask**
   after explaining the available formats and any documented backend requirements.
   BF16 weights, FP8/NVFP4/MXFP8/MXFP4 checkpoints, compute `--dtype` and
   `--kv-cache-dtype` are distinct decisions. Do not add `--quantization`
   merely because the checkpoint declares its own method.
5. Find the matching [serving recipe](https://recipes.vllm.ai/). Verify the
   returned hardware, variant, features and frontend (unknown selectors can
   fall back). If no recipe, use the publisher's instructions and tagged vLLM
   code. Prefer an official compatible stable image; check platform, entrypoint,
   dependencies, frontend and registry digest. Use an older stable for a
   relevant regression; nightly only for a documented unmet requirement,
   with a digest and reason. Record date, selected revision/image, links,
   relevant issues and what remains uncertain. Say “no known blocker found
   for this combination” only after a scoped search.

## Present settings for confirmation

Group unanswered choices in one table: **option | effect | upstream default |
recommended value for this model/hardware and why | user choice**. Prefer
visible explicit defaults when setting them preserves the intended behavior.

| Setting | Starting recommendation |
| --- | --- |
| `--served-model-name`, `--tokenizer-mode` | Literal stable API alias and `auto` unless the checkpoint calls for a specific tokenizer. Preserve required KServe routing aliases. |
| `--max-model-len` | Native declared input + output maximum, not an extended RoPE length. Disclose a recipe/hardware limit instead of claiming the maximum fits. |
| `--tensor-parallel-size` | Use the supplied allocation if known; otherwise propose the recipe’s TP or the upstream default of 1. Keep GPU count and TP consistent without assuming a device model. |
| `--dtype`, `--kv-cache-dtype` | Verify compute dtype separately from weight format; start with checkpoint-compatible compute and `auto` KV unless evidence warrants another choice. |
| `--max-num-seqs`, `--max-num-batched-tokens` | Start at 32 sequences and 4096 scheduler tokens per iteration for mixed generation; not 32 maximum-length sessions or a 4096-token prompt limit. |
| Chunked prefill and prefix caching | Propose both for that traffic, `sha256` for prefix keys. For shared services ask about isolation. If the site's SaltGuard is required, include its actual mount, middleware, `PYTHONPATH` and salt policy; hashing alone is not isolation. Check frontend compatibility. |
| `--gpu-memory-utilization` | Dedicated GPU + extensible KV cache: omit. With that mode disabled use **0.95** as site policy; upstream v0.34.0 resolves unset to 1.0/0.92 respectively. Recheck other releases. Account for competing allocations if specified. |

Use model-specific parsers and templates; a local chat template must exist in
the image or be mounted. Set special load/config formats, attention backend,
decode context parallelism or engine overrides only with supporting evidence.
For explicit speculation, verify draft checkpoint/revision, method, topology
and native support. For CPU use the matching CPU image, cache space and
OpenMP settings derived from actual CPU allocation; do not copy GPU flags or
absolute CPU affinity. Distinguish chat from pooling for embeddings and
classification for rerankers; ensure overrides are valid JSON for that tag.

## Render both deliverables

- One copyable `docker run` and one **standalone** KServe `LLMInferenceService`
  per model, same image, frontend and effective options. Use literal command
  and `args` values, positionals first, CLI options alphabetically. No shell
  substitutions, YAML aliases, shared templates or flags hidden in env.
- In YAML put five English comment lines immediately **before each supplied
  CLI option**, never for an omitted one: `vllm.option`, `vllm.effect`,
  `vllm.default`, `vllm.choice` (value and rationale), `vllm.source` (vLLM CLI
  docs URL and exact option/section). Keep shell comments outside continued
  commands; a paired manifest can supply the identical option annotations.
- Keep logs at INFO, request logging, request IDs, metrics and OTLP traces.
  Include streaming usage for generation. Use the illustrative endpoint
  `http://grafana-alloy.namespace.svc.cluster.local:4318/v1/traces`,
  `OTEL_EXPORTER_OTLP_TRACES_PROTOCOL=http/protobuf`, per-model
  `OTEL_SERVICE_NAME`, `OTEL_TRACES_SAMPLER=parentbased_always_on` and
  `VLLM_SERVER_DEV_MODE=0`. Resolve flags for the selected frontend/tag.
  Do not add `HF_HUB_OFFLINE` or `--enable-prompt-tokens-details`.
- For KServe check installed CRD/version and routing, literal namespace alias,
  volume/Hub source, GPU scheduling and TLS. Replacing the KServe launcher
  means explicitly supplying its relevant arguments. For Docker choose the
  actual image entrypoint, devices, shared memory and model access. Return
  configurations and cited decisions; deployment, tests and benchmarks are
  managed elsewhere.

## Concrete reference pairs

These are review examples from 2026-11-26, not perpetual latest versions or
performance claims. They assume Python, HTTP backend, namespace `genai`,
Hub access, one replica and tool/reasoning support. Substitute the user's
actual namespace, collector, routing/TLS, model access and GPU node labels.
The Docker host must be able to reach the configured collector. The pinned
image digest identifies a registry artifact, not a runtime qualification.

| Model | Selection evidence | Example files |
| --- | --- | --- |
| Gemma 4 26B A4B IT, BF16, TP2 | [Config](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json); native 262144, Gemma parsers | [Manifest](references/gemma.yaml) · [Docker](references/gemma.sh) |
| Qwen3.8 27B FP8, TP2 | [Recipe](https://recipes.vllm.ai/Qwen/Qwen3.8-27B?variant=fp8); Python/stable proposal rather than its specialized image/Rust profile; native 262144 without YaRN | [Manifest](references/qwen.yaml) · [Docker](references/qwen.sh) |
| Inkling 2 Mini NVFP4, 1 × GB200 | [Recipe](https://recipes.vllm.ai/thinkingmachines/Inkling-2-Mini); support postdates v0.34.0, TP1 at 1048576 on GB200, bundled DSpark omitted | [Manifest](references/inkling.yaml) · [Docker](references/inkling.sh) |
| Nanbeige4.3 33B, BF16, TP4 | [Publisher](https://huggingface.co/Nanbeige/Nanbeige4.3-33B); TP4, 524288 and Qwen parsers despite the Llama architecture | [Manifest](references/nanbeige.yaml) · [Docker](references/nanbeige.sh) |
| Ripple 65B Preview NVFP4, 1 × B300 | [Recipe](https://recipes.vllm.ai/ricursiveAI/Ripple-65B-Preview?variant=default); TP1, native 2097152; checkpoint fit alone does not establish full-context capacity | [Manifest](references/ripple.yaml) · [Docker](references/ripple.sh) |
