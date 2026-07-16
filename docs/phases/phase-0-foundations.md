# Phase 0 — Foundations

**Goal:** a documented, running local platform before any product code.
**Course review:** L03 (K8s objects, orchestration) + L04 (Helm).
**Exit criteria:** `git push` → Argo CD syncs a hello service to the kind cluster; docs site live; project board populated.

## Tasks

- [x] Install kind, Helm, go-task
- [x] Monorepo scaffold (docs, infra, services, operator, dashboard, evals)
- [x] Blueprint + ADR-0001 committed
- [x] Multi-node kind cluster config
- [x] Cluster created and verified (`kubectl get nodes` — 3 nodes Ready)
- [x] Argo CD installed (note: the install manifest needs `kubectl apply --server-side`; the ApplicationSet CRD exceeds the client-side annotation limit)
- [x] Hello chart deployed directly via Helm and verified (`MediaHouse is alive`)
- [x] app-of-apps applied with real repoURL; hello re-synced via Argo — Synced/Healthy in ~20s (exit demo ✅)
- [x] CI green on GitHub (docs build + helm lint)
- [x] MkDocs site live: <https://mihiradelkar.github.io/mediahouse/>
- [x] GitHub repo public, 9 milestones + Phase 0/1 issues created

**Phase 0 complete — 2026-07-16.**

## Notes / decisions

- Argo CD's `root` Application points at `infra/argocd/apps/` — adding an Application manifest there is how every future service ships (GitOps from day one).
- The hello chart exists purely to prove the GitOps loop; it gets deleted in Phase 1.
