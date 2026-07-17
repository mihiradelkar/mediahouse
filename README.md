# MediaHouse

> An autonomous, sourced media brand: an AI system that runs a niche media publication end-to-end — it ingests live sources, writes **original, cited, fact-checked** multimodal content, publishes to its own channels via agentic tools, measures engagement, and self-optimizes its editorial strategy. Built as a scalable distributed system on Kubernetes.

**Status:** ✅ Phases 0–1 done · 🏗️ Phase 2 — RAG & persistence · [Docs site](https://mihiradelkar.github.io/mediahouse/) · [Roadmap](ROADMAP.md) · [Blueprint](docs/blueprint.md) · [ADRs](docs/adr/0001-initial-tech-stack.md)

## Why

Most AI-generated content is unsourced slop. MediaHouse takes the opposite bet: every published claim is grounded in a retrieved source, cited inline, and verified by a dedicated fact-check gate before anything ships. The pipeline that enforces that — and the Kubernetes platform it runs on — is the project.

First niche: **AI/ML engineering weekly** (news, papers, releases, tooling).

## How it works

```mermaid
flowchart LR
    A[Ingest\nlive sources] --> B[Index\nRAG knowledge base]
    B --> C[Editorial agent\ndraft + citations]
    C --> D{Fact-check gate}
    D -- fail --> C
    D -- pass --> E[Media generation\naudio · thumbnail · video]
    E --> F[Publisher agent\nMCP tools → channels]
    F --> G[Engagement metrics]
    G --> H[Optimizer\nbandits → RL]
    H --> C
```

Everything between the boxes is an event on NATS JetStream; every stage is an independently scalable service on Kubernetes.

## Repo layout

```
docs/        blueprint, ADRs, phase write-ups, journal   → published via MkDocs
infra/       kind cluster config, Argo CD apps, Helm charts, (Terraform later)
services/    Python microservices (grow phase by phase)
operator/    Go ContentPipeline operator (Phase 6)
dashboard/   Next.js review/analytics UI
evals/       factuality & retrieval eval suites (CI-gated)
```

## Quickstart (dev)

```sh
brew install kind helm go-task
task cluster:up        # multi-node kind cluster
task hello:deploy      # smoke-test workload
task docs:serve        # this documentation, locally
```

## License

[MIT](LICENSE)
