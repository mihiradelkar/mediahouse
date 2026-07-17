# Roadmap

Each phase is a GitHub milestone with an exit demo that must ship before moving on.
Full detail: [docs/blueprint.md](docs/blueprint.md).

- [x] **Phase 0 — Foundations** *(completed 2026-07-16)*
  Monorepo, kind cluster, Argo CD, CI, docs site.
  Exit: `git push` → Argo syncs a hello service; docs site live. ✅
- [x] **Phase 1 — Model serving & inference** *(completed 2026-07-16)*
  Ollama + llm-gateway + streaming chat API + HPA + k6 baseline.
  Exit: SSE chat served from the cluster. ✅
- [ ] **Phase 2 — RAG & persistence**
  Postgres/pgvector, MinIO, source connectors, indexer, cited retrieval.
  Exit: "what happened in AI this week?" answered with citations from our own lake.
- [ ] **Phase 3 — Agentic layer & async**
  NATS JetStream, editorial + fact-check + publisher agents, Listmonk, KEDA.
  Exit: sources in → cited, fact-checked newsletter out, end-to-end in-cluster.
- [ ] **Phase 4 — MLOps & evals**
  MLflow registry, eval-gated CI, guardrails, GitOps repo split, canary rollouts, A/B bandit.
  Exit: prompt change → PR → evals gate → canary → auto-rollback, recorded.
- [ ] **Phase 5 — Observability, scaling, HA**
  Prometheus/Grafana, OTel tracing, Loki, Langfuse, NetworkPolicies, chaos drill, contextual bandit.
  Exit: one Grafana dashboard tells the whole story. → CKA exam window.
- [ ] **Phase 6 — Go operator**
  `ContentPipeline` CRD + controller (Kubebuilder).
  Exit: a new pipeline spins up from one YAML.
- [ ] **Phase 7 — Security, mesh → cloud**
  sealed-secrets, RBAC, mTLS mesh, Terraform GKE/EKS + GPU, vLLM.
  Exit: MediaHouse runs in the cloud on a real domain.
- [ ] **Stretch — Enterprise-ization**
  Personal GitHub org; monorepo split along documented boundaries (apps / platform / gitops / operator).
