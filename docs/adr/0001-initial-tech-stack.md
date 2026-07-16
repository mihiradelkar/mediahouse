# ADR-0001 — Initial tech stack

- **Status:** accepted
- **Date:** 2026-07-16
- **Phase:** 0

## Context

MediaHouse is a solo portfolio project with three simultaneous goals: build a current-market AI/LLM system, run it as a genuine distributed system on Kubernetes, and prepare for the CKA. Constraints: near-zero cost until cloud is deliberately chosen (local-first), one maintainer (operational simplicity beats resume-driven tool sprawl), and no external SaaS for core observability (self-hosting it is a learning objective).

## Decision

| Concern | Choice | Why (vs. main alternative) |
|---|---|---|
| App language | Python 3.12 + FastAPI + Pydantic | LLM ecosystem is Python-first; typed, async, minimal |
| Agents | LangGraph | Stateful, checkpointable graphs vs. ad-hoc chains |
| LLM serving | Ollama (local) → vLLM (GPU, Phase 7), behind an OpenAI-compatible gateway (LiteLLM) | Swap models/providers via config, not code |
| Hosted fallback | One hosted API key for judge models + quality spot-checks | Local-first for cost; the *system* is the deliverable |
| Vector store | Postgres + pgvector (CloudNativePG) | One stateful system to operate vs. adding Qdrant; revisit if retrieval scale demands (would trigger a new ADR) |
| Queue | NATS JetStream | Fraction of Kafka's footprint on a laptop cluster; JetStream gives persistence + acks. Kafka was seriously considered (used in the predecessor course project) — rejected for local RAM cost, not capability |
| Object store | MinIO | S3-compatible now, trivial swap to real S3 in Phase 7 |
| TTS / image / video | Piper (local TTS) → API voices later; hosted image API first; ffmpeg composition for video | Deterministic, cheap; upgrade paths documented per layer |
| GitOps | Argo CD (app-of-apps) | Industry default, great UI for learning; config repo split planned for Phase 4 |
| CI | GitHub Actions | Free for public repos; replaces the predecessor's self-managed Jenkins+Packer stack |
| Packaging | Helm (umbrella + per-service) | Course-aligned and CKA-relevant |
| Local cluster | kind, multi-node | Closest free approximation to the self-managed clusters CKA tests |
| Ingress | Gateway API | Newer standard, now in CKA scope |
| Registry/evals | MLflow + ragas + custom factuality suite | Prompts/models versioned like artifacts; evals gate CI |
| LLM observability | Langfuse (self-hosted) | No-SaaS constraint; token cost + traces + eval scores in-cluster |
| Telemetry | Prometheus + Grafana, OTel → Tempo, Loki | Lighter than the course-era EFK stack on a laptop |
| Autoscaling | HPA + KEDA | KEDA scales queue consumers on JetStream lag — the demo that matters |
| Operator | Go + Kubebuilder (Phase 6) | Course capstone topic and industry standard |
| Dashboard | Next.js | Familiar from day-job stack; deliberate frontend-skill signal |

## Consequences

- Everything runs on one 8 GB-Docker laptop until Phase 7; observability add-ons are opt-in profiles to protect RAM.
- OpenAI-compatibility everywhere means model choices stay reversible.
- pgvector/NATS choices trade peak scale for operational simplicity — each has a named trigger for revisiting.
- Each ⚑-flagged adoption in the blueprint still gets its own focused ADR at adoption time; this ADR records the starting position.
