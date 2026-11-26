#!/bin/sh
# Python frontend; target: 1 x GB200. Match the collector address to the host network.
docker run --rm --name inkling-2-mini \
  --gpus 1 --shm-size 1g -p 8000:8000 \
  -e OTEL_EXPORTER_OTLP_TRACES_PROTOCOL=http/protobuf \
  -e OTEL_SERVICE_NAME=inkling-2-mini \
  -e OTEL_TRACES_SAMPLER=parentbased_always_on \
  -e VLLM_SERVER_DEV_MODE=0 \
  --entrypoint vllm docker.io/vllm/vllm-openai:nightly@sha256:d24e5fc73f0b859bd76c9d2f6f6fa4da3001afd7637f2610876420f3027ea6c7 \
  serve thinkingmachines/Inkling-2-Mini \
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
  --max-model-len 1048576 \
  --max-num-batched-tokens 4096 \
  --max-num-seqs 32 \
  --otlp-traces-endpoint http://grafana-alloy.namespace.svc.cluster.local:4318/v1/traces \
  --port 8000 \
  --prefix-caching-hash-algo sha256 \
  --reasoning-parser inkling \
  --revision c9d028302cd0f035fdf8e7e91f089a4ce94d2195 \
  --served-model-name inkling-2-mini publishers/genai/models/inkling-2-mini \
  --tensor-parallel-size 1 \
  --tokenizer-mode auto \
  --tool-call-parser inkling
