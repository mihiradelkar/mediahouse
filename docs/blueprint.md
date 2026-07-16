# Blueprint — Autonomous Sourced-Media Brand on Kubernetes

**Name:** **MediaHouse** — repo/slug `mediahouse` (confirmed 2026-07-16)
**Owner:** Mihir Adelkar · solo portfolio project · started 2026-07-16
**Status:** Phase 0 — foundations (in progress)

> One-liner: an AI that runs a niche media brand end-to-end — ingests live sources, writes **original, cited, fact-checked** multimodal content (article + audio + short video), publishes to owned channels via agentic MCP tools, measures engagement, and **self-optimizes** its editorial strategy — all running as a scalable distributed system on Kubernetes.

This document is the single source of truth for the build. Each phase below becomes a GitHub **milestone**; each task becomes an **issue**. Every significant tech decision gets an **ADR**. When the repo is scaffolded, this file moves to `docs/blueprint.md` and evolves there.

---

## 1. Product definition

### 1.1 Niche
**"AI/ML engineering weekly"** — news, papers, releases, and tooling for AI engineers.
Why this niche: it's meta (the project demos itself), sources are open APIs (arXiv, GitHub, Hacker News), you can judge output quality yourself, and the audience overlaps with the people who will read your portfolio.

### 1.2 Differentiator (the anti-slop thesis)
Every published claim is **grounded in a retrieved source and cited inline**, verified by a dedicated fact-check pass before publish. Factuality is the product; the eval harness that enforces it is the portfolio centerpiece.

### 1.3 Channels (in rollout order)
1. **Newsletter** — self-hosted **Listmonk** in-cluster (bonus: another stateful K8s service to operate)
2. **Web** — the brand site (Next.js, doubles as the ops dashboard's public face)
3. **X / LinkedIn** — thread + post variants
4. **YouTube Shorts / podcast feed** — after audio/video layers land

### 1.4 Monetization (credibility of the path matters more than revenue)
Paid newsletter tier → sponsor slots (selling slots on media *you own* — not an ad platform) → affiliate links. Instrument revenue as a first-class metric from day one even if it's $0.

### 1.5 Explicit non-goals
- Not a paid-ads platform; no Meta/Google ads APIs
- No reposting/repurposing third-party content — original output with attribution only
- No user-generated content, no multi-tenant SaaS (until "enterprise-ization" stretch)

---

## 2. Success criteria

| Track | Definition of done |
|---|---|
| **Portfolio** | Public monorepo + published docs site + demo video; each phase has a write-up + ADRs; final "enterprise-ization" org split documented |
| **Learning** | All course topics touched hands-on (see §9 phase↔lecture map); comfortable explaining every ADR in an interview |
| **CKA** | Exam passed (booked after Phase 5, ~2–3 weeks of admin-gap drills) |
| **Product** | Pipeline publishes ≥1 fully-automated cited issue/week for 4+ consecutive weeks with factuality gate ≥ threshold and zero manual edits |

---

## 3. System architecture

### 3.1 Services (target end-state)

| # | Service | Kind | Tech | Role |
|---|---|---|---|---|
| 1 | `gateway` | Deployment | FastAPI | Public API + auth + rate limiting; SSE streaming |
| 2 | `ingestion` | CronJobs + Deployment | Python | Source connectors (arXiv, HN, GitHub, RSS); normalize → content lake |
| 3 | `indexer` | Deployment (queue consumer) | Python | Chunk, embed, dedup, topic-cluster → vector store |
| 4 | `editorial-agent` | Deployment (queue consumer) | LangGraph | Story selection + drafting with inline citations |
| 5 | `factcheck` | Deployment (queue consumer) | Python + evals | Claim extraction → per-claim verification vs sources → publish gate |
| 6 | `media-gen` | Deployment (queue consumer, GPU-ready) | Python | TTS audio, thumbnails, short-video composition (ffmpeg) |
| 7 | `publisher` | Deployment | LangGraph + MCP | Channel formatting + scheduling; calls MCP tool servers |
| 8 | `mcp-tools` | Deployments (one per channel) | Python MCP servers | Listmonk / X / LinkedIn / YouTube tool servers |
| 9 | `metrics-collector` | CronJob + webhooks | Python | Pull engagement (opens, CTR, watch time, subs) → warehouse |
| 10 | `optimizer` | Deployment | Python (bandits → RL) | Chooses topics, headlines, thumbnails, send times |
| 11 | `dashboard` | Deployment | Next.js | Review/approve queue, pipeline status, growth analytics |
| 12 | `llm-gateway` | Deployment | LiteLLM (or custom) | One OpenAI-compatible endpoint; routes local vLLM/Ollama ↔ hosted APIs; semantic cache |
| — | Postgres (+pgvector) | StatefulSet | CloudNativePG | System of record + vector store |
| — | NATS JetStream | StatefulSet | NATS | Event backbone (work queues between all stages) |
| — | Listmonk | Deployment + Postgres | Listmonk | Newsletter delivery |
| — | MinIO | StatefulSet | MinIO | Object store (media artifacts, source snapshots) |
| — | MLflow, Langfuse | Deployments | — | Registry + LLM observability (Phase 4–5) |

### 3.2 Event flow (NATS subjects)

```
ingest.raw        → indexer
index.ready       → editorial-agent          (topic clusters ready)
draft.created     → factcheck
draft.approved    → media-gen  (parallel)    + publisher (text channels)
media.ready       → publisher
publish.done      → metrics-collector (schedule)
metrics.updated   → optimizer
optimizer.policy  → editorial-agent / publisher (next-cycle decisions)
```

Human-in-the-loop: dashboard approval sits between `draft.approved` and `publisher` initially; flip to full-auto per-channel once factuality gate is trusted.

### 3.3 Content pipeline states
`SOURCED → INDEXED → DRAFTED → FACTCHECKED(pass|fail) → (APPROVED) → MEDIA_READY → SCHEDULED → PUBLISHED → MEASURED`
Persisted in Postgres; every transition emits a NATS event + OTel span. This state machine later becomes the **operator's CRD status** (Phase 6).

---

## 4. Tech stack (each ⚑ = write an ADR when adopted)

| Concern | Choice | Notes |
|---|---|---|
| App language | Python 3.12 + FastAPI + Pydantic | uv for deps ⚑ |
| Agents | LangGraph | stateful graphs; LangChain only where it helps ⚑ |
| LLM serving | Ollama (local kind) → vLLM (GPU, cloud) behind `llm-gateway` | OpenAI-compatible everywhere ⚑ |
| Hosted fallback | one API key (Claude) for quality spot-checks + judge models | keep local-first for cost |
| Embeddings | local sentence-transformers → API if quality demands ⚑ |
| Vector store | **pgvector** in CloudNativePG Postgres; Qdrant only if outgrown ⚑ |
| Queue | **NATS JetStream** ⚑ (ADR must discuss Kafka — old project used it; NATS chosen for footprint) |
| Object store | MinIO ⚑ |
| TTS | Piper (local, fast) → API voice upgrade later ⚑ |
| Image gen | hosted API first; SDXL local as stretch ⚑ |
| Video | ffmpeg composition (TTS + captions + stills) — deterministic, cheap ⚑ |
| GitOps | Argo CD ⚑ · CI: GitHub Actions · packaging: Helm (umbrella + per-service) |
| Local cluster | kind (multi-node) · Ingress: **Gateway API** ⚑ |
| Registry/evals | MLflow (prompts as versioned artifacts) · ragas + custom factuality suite ⚑ |
| LLM observability | **Langfuse self-hosted** ⚑ (no SaaS — personal-project constraint) |
| Telemetry | Prometheus + Grafana · OTel → Tempo · Loki ⚑ (lighter than course EFK) |
| Autoscaling | HPA + **KEDA** (scale consumers on JetStream lag) ⚑ |
| Operator | Go + Kubebuilder — `ContentPipeline` CRD (Phase 6) |
| Security | RBAC, NetworkPolicies, sealed-secrets ⚑, later Istio mTLS |
| Cloud (Phase 7) | GKE or EKS ⚑ — decide when needed; GPU node pool for vLLM |

**Rule:** ADRs are written *when the decision is made*, in `docs/adr/`, MADR format, numbered. ADR-0001 = this stack table.

---

## 5. Data model (core tables, Postgres)

- `sources` — id, connector, url, fetched_at, license/attribution, raw ref (MinIO), hash (dedup)
- `chunks` — source_id, text, embedding (pgvector), metadata (recency, entities)
- `topics` — cluster id, label, score, window
- `drafts` — topic_id, body_md, citations[] (claim → chunk_id), model+prompt version, state
- `claims` — draft_id, text, chunk_id, verdict (supported/unsupported/uncertain), judge score
- `media_assets` — draft_id, kind (audio/thumb/video), MinIO ref, gen params
- `publications` — draft_id, channel, external_id, scheduled_at, published_at, variant (headline/thumb A|B)
- `engagement` — publication_id, metric (opens/ctr/watch/subs/revenue), value, captured_at
- `decisions` — optimizer run id, context, arm chosen, reward realized (bandit log — this is RL gold)

---

## 6. Agent & MCP design

### 6.1 Editorial agent (LangGraph)
Nodes: `select_topic` (optimizer policy + topic scores) → `retrieve` (recency-weighted, reranked) → `outline` → `draft` (inline `[n]` citations required) → `self_critique` → `emit`. State checkpointed (Postgres saver) so runs are resumable — demo of durable agent execution.

### 6.2 Fact-check pipeline (the moat)
1. Claim extraction (LLM) → atomic claims
2. Per-claim: retrieve cited chunk → NLI-style verification (LLM-judge w/ rubric, temperature 0)
3. Gate: any `unsupported` claim → bounce to editorial with feedback (max 2 loops) → else pass
4. Every verdict logged to Langfuse + `claims` table → becomes regression eval set in Phase 4

### 6.3 Publisher agent + MCP tool servers
One MCP server per channel exposing typed tools (`create_campaign`, `send_newsletter`, `post_thread`, `upload_short`, `schedule`). Publisher agent composes them; per-channel formatting prompts versioned in MLflow. Rate-limit + retry logic lives in the MCP server (ambassador pattern — course callback).

### 6.4 Optimizer (RL track — deliberately staged)
- **Stage A (Phase 3–4):** ε-greedy → Thompson-sampling bandit over headline/thumbnail variants (A/B) and send time. Reward: CTR/opens.
- **Stage B (Phase 5):** contextual bandit (topic features, day, channel) for topic selection; off-policy evaluation from `decisions` log.
- **Stage C (stretch):** sequential strategy (weekly cadence/mix) framed as RL proper; document honestly as experimental. This staging closes the "media brand is RL-lite" gap while staying defensible.

---

## 7. Phase plan (each = GitHub milestone; tasks = issues)

> Cadence assumption: ~8–12 h/week. Every phase ends with: docs page + ADRs merged, demo GIF in README, retro note in `docs/journal/`.

### Phase 0 — Foundations (~1 wk)
Review: L03 (orchestration, K8s objects) + L04 (Helm) refresher.
Tasks: install kind+helm · monorepo scaffold (§8) · kind multi-node cluster config · Argo CD installed, app-of-apps pattern · GitHub Actions CI (lint/test/build, path-filtered) · MkDocs Material → GitHub Pages · ADR-0001 stack · README hero + ROADMAP · GitHub Project board + milestones + Phase 0–1 issues.
**Exit:** `git push` → Argo syncs a hello service to kind; docs site live; board populated.

### Phase 1 — Model serving & inference (~1–2 wk)
Review: L06 (deployments, service discovery).
Tasks: deploy Ollama (small model) as Deployment w/ probes+limits · `llm-gateway` (LiteLLM) with routing config + hosted fallback · `gateway` FastAPI with SSE chat endpoint · HPA on gateway · load test (k6) and record baseline.
**Exit (showable):** curl/SSE chat against *your* cluster endpoint; README demo GIF.

### Phase 2 — RAG & persistence (~2 wk)
Review: L06 (persistent storage, stateful services) + L07 (batch).
Tasks: CloudNativePG + pgvector (StatefulSet, PVCs, backups) · MinIO · `ingestion` connectors (arXiv, HN, GitHub releases) as CronJobs · `indexer` (chunk/embed/dedup/cluster) · retrieval API w/ citations + reranking · retrieval quality harness v0 (golden questions).
**Exit:** ask "what happened in AI this week?" → grounded, cited answer from your own lake.

### Phase 3 — Agentic layer & async (~2 wk)
Review: L07 (event-driven, sidecar/ambassador/adapter).
Tasks: NATS JetStream (StatefulSet) · pipeline state machine in Postgres · editorial agent (LangGraph, checkpointed) · fact-check v1 (claim extraction + judge + gate) · Listmonk deployed · `mcp-tools/listmonk` MCP server · publisher agent (newsletter only) · dashboard v0 (approve queue) · KEDA scaling consumers on queue lag.
**Exit (big one):** end-to-end — sources in Monday, cited draft fact-checked, human-approved, newsletter sent — all in-cluster.

### Phase 4 — MLOps & evals (~1–2 wk)
Review: L04 (Helm deep), GitOps promotion patterns.
Tasks: MLflow (prompt/model registry; every draft records prompt+model version) · eval suite in CI: factuality regression (from `claims`), retrieval quality, style/format checks — PRs changing prompts must pass evals · guardrails (PII scrub, injection heuristics on sourced text) · semantic cache in llm-gateway · **split `-gitops` config repo** (ADR: why — CI writing to the repo Argo watches causes sync loops) · canary rollout for one service via Argo Rollouts · bandit Stage A live (headline A/B in newsletter).
**Exit:** prompt change → PR → evals gate → canary → auto-rollback demo recorded.

### Phase 5 — Observability, scaling, HA (~2 wk)
Review: L09 (resource mgmt, netpol, node maintenance, autoscaling) + L11 (tracing).
Tasks: Prometheus + Grafana (pipeline dashboard: stage latencies, queue lag, factuality pass-rate, token cost) · OTel tracing across every pipeline hop → Tempo · Loki logs · Langfuse self-hosted (traces, cost, eval scores) · NetworkPolicies (default-deny per namespace) · PDBs + anti-affinity · chaos drill: kill nodes/pods mid-pipeline, verify no lost work (JetStream ack) · optimizer Stage B (contextual bandit) · **book CKA; start admin-gap drills** (etcd backup/restore, kubeadm, node troubleshooting — killer.sh).
**Exit:** one Grafana dashboard tells the whole story; chaos drill written up. → **CKA exam window.**

### Phase 6 — Go operator (~2–3 wk)
Review: L12 (internals, extending K8s). Closes unfinished business — the A07 course operator was never completed.
Tasks: Go + Kubebuilder `ContentPipeline` CRD — spec: sources, cadence, channels, factuality threshold, auto/approve mode; controller reconciles: ensures CronJobs/consumers exist, watches pipeline state, surfaces `.status` (last issue, pass-rate, next run) · finalizers + events · `kubectl get contentpipelines` shows the brand's health · e2e test w/ envtest.
**Exit:** create a new pipeline (different niche!) by applying one YAML — the whole stack self-assembles.

### Phase 7 — Security, mesh → cloud (~2 wk)
Review: L09/L12 (securing K8s) + L11 (Istio) + L03 (VPC/hybrid).
Tasks: sealed-secrets · least-priv RBAC per service · Istio (or Linkerd ⚑) mTLS between services · rate limiting at gateway · Terraform GKE/EKS ⚑ + GPU node pool · vLLM on GPU replacing Ollama route · DNS + TLS for public site/newsletter · cost guardrails (budgets, scale-to-zero for media-gen).
**Exit:** the brand runs in the cloud on real domain; local kind remains the dev env.

### Stretch — Enterprise-ization milestone
Graduate to personal GitHub **org**: split monorepo into domain repos (apps / platform / gitops / operator), org-level branch protection + CODEOWNERS, per-repo CI. ADR documents *why each boundary* — the evolution story is the flex. Optional: multi-niche = multi-tenant (one `ContentPipeline` CR per brand).

---

## 8. Monorepo layout (Phase 0 target)

```
mediahouse/
├── README.md · ROADMAP.md · CHANGELOG.md · LICENSE
├── .github/ (workflows, ISSUE_TEMPLATE, PR template)
├── docs/ (blueprint.md ← this file · adr/ · phases/ · journal/ · diagrams/)  → MkDocs
├── infra/
│   ├── kind/            cluster config
│   ├── argocd/          app-of-apps
│   ├── helm/            umbrella + per-service charts
│   └── terraform/       (Phase 7)
├── services/
│   ├── gateway/ · ingestion/ · indexer/ · editorial-agent/ · factcheck/
│   ├── media-gen/ · publisher/ · metrics-collector/ · optimizer/ · llm-gateway/
│   └── mcp-tools/{listmonk,x,linkedin,youtube}/
├── operator/            (Phase 6, Go)
├── dashboard/           (Next.js)
├── evals/               golden sets, factuality suite, CI eval runner
└── Taskfile.yml         task cluster:up · task deploy · task evals · task docs
```

---

## 9. Course-review & CKA integration

| Phase | Lectures to review first | CKA domains exercised |
|---|---|---|
| 0 | L03 K8s objects, L04 Helm | kubectl, config, Helm |
| 1 | L06 deployments/discovery | workloads, services, probes |
| 2 | L06 storage/stateful, L07 batch | storage, StatefulSets, Jobs |
| 3 | L07 patterns/event-driven | multi-container, init, scheduling |
| 4 | L04 + GitOps | rollouts/rollbacks |
| 5 | L09 all, L11 tracing | netpol, logging, troubleshooting, autoscaling |
| 6 | L12 internals | (beyond CKA — CRDs/controllers) |
| 7 | L09/L12 security, L11 Istio, L03 VPC | RBAC, security |
| CKA drills | — | etcd backup/restore, kubeadm upgrade, node NotReady, static pods (killer.sh ×2) |

**CKA booking rule:** book during Phase 5 for a date ~3 weeks out.

---

## 10. Documentation & portfolio outputs

- **Per phase:** `docs/phases/NN.md` write-up · ADRs · README demo GIF · journal retro
- **Docs site:** MkDocs Material on GitHub Pages from day one
- **Narrative artifacts:** architecture Mermaid diagrams in-repo; final demo video; optional dev.to build-log series (great for the media-brand meta-story: the brand can cover its own construction)
- **Interview pack (end):** one-pager architecture, ADR index, "hardest bug" stories from journal

## 11. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Scope creep (biggest) | Phase exits are contracts — ship the exit demo, cut everything else forward |
| Local LLM quality poor | judge quality at gateway with hosted spot-checks; the *system* is the deliverable |
| Platform API gates (X/YouTube) | newsletter-first (Listmonk is yours); add channels opportunistically |
| kind RAM pressure | 8 GB Docker; observability profile off by default (`task cluster:obs-on`) |
| Go unfamiliarity at Phase 6 | prototype controller logic w/ kopf (Python) in a spike, then port |
| Bandit cold-start / tiny audience | simulate engagement in dev (replay distributions); honest about sample sizes in docs |
| Motivation dip mid-project | weekly showable exits + public board = external accountability |

## 12. Immediate next actions

1. **Phase 0 scaffold** (local first, nothing pushed): repo tree above, ADR-0001, kind config, CI, MkDocs
2. Name confirmed: **MediaHouse** (`mediahouse`)
3. Create GitHub repo + milestones (Phases 0–7 + stretch) + Phase 0/1 issues via `gh`
4. First end-to-end: hello-service through Argo CD → then Phase 1

