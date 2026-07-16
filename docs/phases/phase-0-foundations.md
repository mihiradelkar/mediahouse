# Phase 0 — Foundations

**Goal:** a documented, running local platform before any product code.
**Course review:** L03 (K8s objects, orchestration) + L04 (Helm).
**Exit criteria:** `git push` → Argo CD syncs a hello service to the kind cluster; docs site live; project board populated.

## Tasks

- [x] Install kind, Helm, go-task
- [x] Monorepo scaffold (docs, infra, services, operator, dashboard, evals)
- [x] Blueprint + ADR-0001 committed
- [x] Multi-node kind cluster config
- [ ] Cluster created and verified (`kubectl get nodes`)
- [ ] Argo CD installed; app-of-apps applied (repoURL set after repo is pushed)
- [ ] Hello chart synced via Argo (exit demo)
- [ ] CI green on GitHub (docs build + helm lint)
- [ ] MkDocs site on GitHub Pages
- [ ] GitHub repo public, milestones (Phases 0–7 + stretch) + Phase 0/1 issues created

## Notes / decisions

- Argo CD's `root` Application points at `infra/argocd/apps/` — adding an Application manifest there is how every future service ships (GitOps from day one).
- The hello chart exists purely to prove the GitOps loop; it gets deleted in Phase 1.
