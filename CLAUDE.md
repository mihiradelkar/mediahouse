# CLAUDE.md — working rules for MediaHouse

Guidance for Claude Code (and any AI agent) working in this repo. Read this first, every session.

## What this project is

**MediaHouse** — an autonomous, sourced media brand: an AI that runs a niche publication ("AI/ML engineering weekly") end-to-end — ingests live sources → RAG → **original, cited, fact-checked** multimodal content → agentic publish via MCP tools → engagement metrics → self-optimizing editorial loop. It runs as a scalable distributed system on Kubernetes.

It is also a **solo learning project**: a from-scratch re-do of CSYE 7125 (Advanced Cloud Computing) owning every layer, plus **CKA** exam prep. The platform is the deliverable; the factuality gate is the differentiator.

**Owner:** Mihir · solo portfolio project · started 2026-07-16.
**Status:** ✅ Phases 0–1 complete · 🏗️ Phase 2 — RAG & persistence.

## Source of truth (don't duplicate these — update them)

- **[docs/blueprint.md](docs/blueprint.md)** — the master plan: product, architecture, tech stack, data model, agent design, phase plan, risks. Everything traces back here.
- **[ROADMAP.md](ROADMAP.md)** — phase checklist + exit demos.
- **[docs/adr/](docs/adr/)** — the decision log (MADR format). This is the "why", the lab notebook.
- **[docs/phases/](docs/phases/)** — per-phase write-ups.
- **[docs/journal/](docs/journal/)** — dated dev journal / retros.

## How to work here

- **Tie every piece of work to a phase.** Phase exits (in blueprint §7 / ROADMAP) are *contracts* — ship the exit demo, cut everything else forward. Guard against scope creep; it's the #1 project risk.
- **Review the matching course lecture before building that layer** (blueprint §9 maps phase → lecture → CKA domain).
- **Write an ADR when a significant tech decision is made** — not after. MADR format, numbered, in `docs/adr/`. Discuss the rejected alternative (e.g. ADR must say why NATS over Kafka).
- **End every phase with:** a `docs/phases/NN.md` write-up + merged ADRs + a README demo GIF + a `docs/journal/` retro.
- **Languages:** Python 3.12 (FastAPI/Pydantic, `uv` for deps) for AI/app services; Go (Kubebuilder) for the operator in Phase 6.
- **GitOps is the deploy path:** commit → Argo CD syncs to the kind cluster. Don't `kubectl apply` app workloads by hand; change the Helm values / manifests Argo watches. (Argo git poll ≈ 3 min until a webhook is added.)
- **Never commit to `main`.** Branch → PR → squash merge; `main` is protected. Full workflow in [CONTRIBUTING.md](CONTRIBUTING.md). Fill the PR template, keep CI green, write an ADR for significant decisions.

## Guardrails specific to this project

- **Own the mental model.** This is both a build and a study effort, and the two are in tension. Do **not** hand over manifests/code the owner can't explain back in their own words — especially anything CKA-relevant (RBAC, netpol, storage, scheduling, troubleshooting). The CKA is a hands-on, no-AI exam; generating things faster than they're understood defeats the point. When output is non-obvious, explain the "why", not just the "what".
- **No organization resources.** Personal portfolio project. Do **not** use org GitHub repos, Linear, PostHog, Sentry, or any employer/SaaS accounts. Track with self-owned free tools only: public GitHub repo + Issues + Projects board + a milestone per phase; in-repo Markdown + ADRs + Mermaid; MkDocs Material → GitHub Pages. App observability is **self-hosted in-cluster** (Langfuse, Prometheus/Grafana), never SaaS.
- **Cost near-zero until deliberate.** Local `kind` first (also closest to the self-managed clusters CKA tests). Move to GKE/EKS only in Phase 7, or earlier only if a GPU node pool is genuinely needed for vLLM.
- **Explicit non-goals:** no paid-ads-platform features (employer-conflict separation), no reposting/repurposing third-party content — original output with attribution only.

## Repo & tooling conventions

- **Monorepo** (`services/`, `infra/`, `operator/`, `dashboard/`, `evals/`, `docs/`). Will split into a GitOps config repo ~Phase 4 and a GitHub org late — each split documented as an ADR.
- **Task runner:** `Taskfile.yml`. Common: `task cluster:up`, `task deploy`, `task evals`, `task docs:serve`.
- **CI:** GitHub Actions, path-filtered (docs build + helm lint today; eval-gated from Phase 4).
- **Images (current):** built locally + `kind load` (e.g. gateway tag `0.1.x`). A GHCR workflow exists but the package must be flipped **public** before switching Helm values to `ghcr.io`.

## Gotchas already learned (save yourself the debugging)

- **Argo CD install needs `--server-side`** — the CRD exceeds the 256 KB client-side apply limit.
- **LiteLLM (`llm-gateway`) needs a 2Gi memory limit** — it OOMKills at 1Gi with *empty* logs; check `lastState.terminated`.
- **Cap `max_tokens` for CPU inference** — Ollama on CPU is ~19s/chat; unbounded tokens hang.
- **Child Argo `Application`s need the `resources-finalizer.argocd.argoproj.io` finalizer** — otherwise pruning orphans the workloads.

## Interaction preferences

- Be direct and opinionated; give a recommendation, not a survey. Flag scope creep.
- Prefer solo-buildable, K8s-native, well-documented, CKA-relevant choices.
- When suggesting a decision worth keeping, offer to write the ADR.
