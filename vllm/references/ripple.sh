#!/bin/sh
# Python frontend; target: 1 x B300. Match the collector address to the host network.
docker run --rm --name ripple-65b-preview-nvfp4 \
  --gpus 1 --shm-size 1g -p 8000:8000 \
  -e OTEL_EXPORTER_OTLP_TRACES_PROTOCOL=http/protobuf \
  -e OTEL_SERVICE_NAME=ripple-65b-preview-nvfp4 \
  -e OTEL_TRACES_SAMPLER=parentbased_always_on \
  -e VLLM_SERVER_DEV_MODE=0 \
  --entrypoint vllm docker.io/vllm/vllm-openai:v0.34.0@sha256:20fdb089454afbb324efa4110a2c025ff7b27cc1a086e07aa580b18df8ad1ce1 \
  serve ricursiveAI/Ripple-65B-Preview-NVFP4 \
  --dtype bfloat16 \
  --enable-auto-tool-choice \
  --enable-chunked-prefill \
  --enable-force-include-usage \
  --enable-log-requests \
  --enable-per-request-metrics \
  --enable-prefix-caching \
  --enable-request-id-headers \
  --kv-cache-dtype auto \
  --logging-config.log_level INFO \
  --max-model-len 2097152 \
  --max-num-batched-tokens 4096 \
  --max-num-seqs 32 \
  --otlp-traces-endpoint http://grafana-alloy.namespace.svc.cluster.local:4318/v1/traces \
  --port 8000 \
  --prefix-caching-hash-algo sha256 \
  --reasoning-parser ripple \
  --revision b4b4e36de43b5401f95c8e467cb3d1a355fd1e9f \
  --served-model-name ripple-65b-preview-nvfp4 publishers/genai/models/ripple-65b-preview-nvfp4 \
  --tensor-parallel-size 1 \
  --tokenizer-mode auto \
  --tool-call-parser ripple
