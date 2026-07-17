# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Phase 1: Ollama (qwen2.5:0.5b) + LiteLLM llm-gateway + FastAPI SSE `gateway` service, HPA (verified 2→3 under load), metrics-server, k6 baseline suite, GHCR build workflow, ADR-0002

### Fixed
- llm-gateway OOMKill: LiteLLM needs a 2Gi memory limit at boot
- gateway: `max_tokens` capped (default 256) — uncapped CPU generations ran 60s+

### Removed
- `hello` smoke-test chart and Argo app (Phase 0 scaffolding; pruned via GitOps)
- Monorepo scaffold: docs (MkDocs Material), infra (kind, Argo CD app-of-apps, Helm), CI workflows
- Project blueprint (`docs/blueprint.md`) and ADR-0001 (initial tech stack)
- Multi-node kind cluster config and `hello` smoke-test chart
