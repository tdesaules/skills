#!/bin/sh
# Python frontend; target: 2 x H100 80 GB. Match the collector address to the host network.
docker run --rm --name gemma-4-26b-a4b-it \
  --gpus 2 --shm-size 1g -p 8000:8000 \
  -e OTEL_EXPORTER_OTLP_TRACES_PROTOCOL=http/protobuf \
  -e OTEL_SERVICE_NAME=gemma-4-26b-a4b-it \
  -e OTEL_TRACES_SAMPLER=parentbased_always_on \
  -e VLLM_SERVER_DEV_MODE=0 \
  --entrypoint vllm docker.io/vllm/vllm-openai:v0.34.0@sha256:20fdb089454afbb324efa4110a2c025ff7b27cc1a086e07aa580b18df8ad1ce1 \
  serve google/gemma-4-26B-A4B-it \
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
  --max-model-len 262144 \
  --max-num-batched-tokens 4096 \
  --max-num-seqs 32 \
  --otlp-traces-endpoint http://grafana-alloy.namespace.svc.cluster.local:4318/v1/traces \
  --port 8000 \
  --prefix-caching-hash-algo sha256 \
  --reasoning-parser gemma4 \
  --revision 4d7ae4984b7db7de8f8457170b3f1a419ee76d52 \
  --served-model-name gemma-4-26b-a4b-it publishers/genai/models/gemma-4-26b-a4b-it \
  --tensor-parallel-size 2 \
  --tokenizer-mode auto \
  --tool-call-parser gemma4
