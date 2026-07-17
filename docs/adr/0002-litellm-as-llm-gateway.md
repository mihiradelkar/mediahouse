# ADR-0002 — LiteLLM as the LLM gateway

- **Status:** accepted
- **Date:** 2026-07-16
- **Phase:** 1

## Context

Every service that calls a model should depend on one stable, OpenAI-compatible endpoint — never on a specific provider. We need routing (local Ollama today, vLLM on GPU later, hosted APIs as fallback/judges), and later semantic caching and cost controls, without touching application code.

## Options considered

1. **Call Ollama directly from services** — simplest, but couples every service to Ollama's API; no fallback, no routing, no future cache point.
2. **Custom FastAPI router** — full control and a fun build, but reimplements provider adapters, retries, and fallbacks that already exist; maintenance cost lands on one person.
3. **LiteLLM proxy** — OpenAI-compatible front for 100+ providers, config-driven `model_list`, built-in router fallbacks, health endpoints; single container.

## Decision

LiteLLM proxy (option 3), deployed via Helm with a ConfigMap-driven config. The `default` model route points at `ollama_chat/qwen2.5:0.5b`; an optional values-gated hosted fallback (Anthropic) can be enabled with a Secret. Services only ever call `http://llm-gateway:4000/v1/chat/completions`.

## Consequences

- Model/provider swaps are a values change, not a code change (proved on day one: the gateway service knows only `LLM_GATEWAY_URL`).
- Semantic caching (Phase 4) and cost tracking get a natural single choke point.
- Operational lesson recorded: the LiteLLM container needs a **2Gi memory limit** — at 1Gi it is OOMKilled (exit 137) before the server binds.
- We accept a Python proxy on the hot path (~ms overhead — negligible next to CPU inference).
