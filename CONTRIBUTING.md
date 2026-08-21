# Contributing to MediaHouse

Solo project, but run like a team repo on purpose — the workflow itself is part of the portfolio. These are the rules for every change.

## The golden rule

**Never commit to `main` directly.** Every change goes through a branch and a pull request. `main` is protected and always deployable (Argo CD syncs from it).

## Branch → PR workflow

1. **Branch off `main`.** Name it `<type>/<short-desc>`, e.g. `feat/pgvector-store`, `fix/argocd-finalizer`, `docs/phase-2-writeup`. For phase work, `phase-2/indexer` is fine too.
2. **Commit with [Conventional Commits](https://www.conventionalcommits.org/)** titles: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, with an optional scope — e.g. `fix(gateway): cap max_tokens`.
3. **Open a PR** and fill in the [template](.github/PULL_REQUEST_TEMPLATE.md) — the *what*, the phase/issue link, and the checklist.
4. **CI must be green** — `docs-build`, `helm-lint`, and `gateway-tests` all pass. (Eval suite joins the gate from Phase 4.)
5. **Address the review.** CodeRabbit reviews every PR automatically. Resolve or explicitly reply to each comment — but *you* decide what's correct; the bot is a reviewer, not the authority (see "Own the mental model" below).
6. **Squash merge.** One PR = one clean, Conventional-Commit-titled commit on `main`. The branch auto-deletes.

## Branch protection on `main` (enforced)

- PR required before merge — no direct pushes
- Required status checks: `docs-build`, `helm-lint`, `gateway-tests` (branch must be up to date)
- 1 approving review (CodeRabbit) + all conversations resolved
- Linear history (squash only; no merge commits, no force-push, no branch deletion)
- Admins retain a bypass so a solo maintainer is never locked out — use it only when a required review genuinely can't be obtained, and note why in the PR.

## Definition of done for a PR

- [ ] Docs updated (phase write-up / README / blueprint if behavior changed)
- [ ] **ADR written** if this makes a significant tech decision (MADR format, `docs/adr/`)
- [ ] Tied to a phase and/or issue (`closes #N`)
- [ ] CI green

## Own the mental model

If you can't explain what the change does in your own words, don't merge it — no matter how confident CI or CodeRabbit is. This matters doubly for CKA-relevant Kubernetes work (RBAC, netpol, storage, scheduling): the exam is hands-on and AI-free. Docs and reviews support your understanding; they don't replace it.
