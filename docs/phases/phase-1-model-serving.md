# Phase 1 — Model serving & inference

**Goal:** a running LLM behind our own streaming API, fully GitOps-managed.
**Course review:** L06 (deployments, service discovery, probes).
**Exit criteria:** SSE streaming chat served from the cluster. ✅

## What shipped

| Component | What it is |
|---|---|
| `ollama` (ns `llm`) | qwen2.5:0.5b on CPU; model-cache PVC; postStart model pull; readiness gated on the model actually being present |
| `llm-gateway` | LiteLLM proxy — OpenAI-compatible routing, optional hosted fallback ([ADR-0002](../adr/0002-litellm-as-llm-gateway.md)) |
| `gateway` | FastAPI service, `POST /v1/chat` streams tokens over SSE; 3 unit tests; HPA 2–5 replicas @ 70% CPU |
| `metrics-server` | enables HPA on kind (`--kubelet-insecure-tls`) |
| `evals/k6/baseline.js` | chat-latency and throughput/HPA load modes |

Request path: `client → gateway (SSE) → llm-gateway (LiteLLM) → ollama (qwen2.5:0.5b)`

## Performance baseline (kind on laptop, CPU inference)

| Measurement | Result |
|---|---|
| Chat completion, 48 tokens, single request | ~19 s (≈2.5 tok/s) |
| Chat completion, 2 concurrent VUs, p95 | 48 s (Ollama serializes; requests queue) |
| Gateway throughput (`/healthz`, 40 VUs) | 745 req/s, p95 6.9 ms, 0 failures |
| Gateway throughput (120 VUs) | 2,260 req/s, p95 5.7 ms, 0 failures (339k reqs) |
| HPA under 120-VU load | CPU 96% → scaled 2→3 replicas → CPU ~60%; scale-down after the default 5-min stabilization window |

The inference numbers are deliberately honest: a 0.5b model on a 2-CPU-limited pod is slow. Known levers, in order: raise Ollama CPU limit, `OLLAMA_NUM_PARALLEL` for concurrency, a quantized larger model — and ultimately vLLM on a GPU node pool (Phase 7).

## Lessons learned (the real curriculum)

1. **LiteLLM OOMKill** — CrashLoopBackOff with *empty logs*; `kubectl describe` showed exit 137 / OOMKilled. Boot footprint exceeds 1Gi; 2Gi is safe. Diagnosis path worth remembering: empty logs → check `lastState.terminated`.
2. **Uncapped generation** — first end-to-end test ran 60s+ because no `max_tokens` was set; small models ramble. Gateway now defaults to 256, caps at 1024.
3. **Argo poll latency** — image-tag changes take up to ~3 min to roll (git poll interval). Fine for now; webhooks can make it instant later.
4. **GitOps discipline held** — the OOM fix went through git → Argo, not `kubectl edit`. The values file carries the "why" as a comment.
5. **App-of-apps prune orphans resources without a finalizer** — deleting `hello.yaml` from git removed the *Application* but left its Deployment/Service running. Child Applications need `resources-finalizer.argocd.argoproj.io` for deletion to cascade; all app manifests now carry it.

## Deferred / follow-ups

- GHCR publish workflow exists but the deployment uses a locally-built image (`kind load`) until the GHCR package is flipped public (one-time UI action).
- Hosted fallback is values-gated off; enable when an API key Secret is provisioned.
