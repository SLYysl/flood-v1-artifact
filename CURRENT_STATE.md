# CURRENT_STATE — Flood v2 Controlled-Overlap Preprint
> 更新时间: 2026-08-19 03:18 | 线程: research-complete; distribution pending

## 目标
- Publish a narrow, reviewer-readable Flood controlled-overlap preprint and public-safe artifact.

## 已做
- Zenodo integration is enabled for the GitHub repository.
- The methodology-tightened design, claim boundary, and release boundary are frozen.
- Sanitized 144-row controlled-overlap evidence independently reproduces 48/24/0 useful hits and 103/53/0 step advantage.
- Deterministic assets: `paper/Flood_v2_Preprint.pdf` and `paper/Flood_v2_arXiv_Source.tar.gz`; main text ends on page 10.
- Frozen release-content commit: `4f13dc6c1ff4c5c925c4dc624a58dd238cc3b097`; review-record commit: `97b428c`.
- PDF SHA-256 `6de0d689...7850a`; source SHA-256 `042f5432...21da`.
- Fresh source compile, 24 tests, citations, both reproductions, hashes, and public-safety validation pass.
- Methodology and devil's-advocate reviews have no unresolved critical/major blocker; C3 was excluded by the read-only design gate.

## 未做 / 下一步
- Await user confirmation before merge, tag, GitHub Release, Zenodo ingestion, DOI update, or arXiv submission.
- Distribution-complete status remains false until those external steps are explicitly authorized and verified.

## 关键约束 / 红线
- Keep the active Flood/C3 work isolated and read-only from paper work.
- Exclude FOG and unsealed C3 evidence by default.
- Do not claim total-compute advantage or population-level generality.
- No tag, release, Zenodo deposit, or deployment without user confirmation.
- Branch to sync only: `agent/flood-v2-preprint`; no merge or release side effect.

## 关键路径 / 文件
- Design: `docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md`
- Branch: `agent/flood-v2-preprint`
