# CURRENT_STATE — Flood v2 Controlled-Overlap Preprint
> 更新时间: 2026-08-19 02:52 | 线程: v2 assets built; review gate next

## 目标
- Publish a narrow, reviewer-readable Flood controlled-overlap preprint and public-safe artifact.

## 已做
- Zenodo integration is enabled for the GitHub repository.
- The methodology-tightened design, claim boundary, and release boundary are frozen.
- Sanitized 144-row controlled-overlap evidence independently reproduces 48/24/0 useful hits and 103/53/0 step advantage.
- Deterministic assets: `paper/Flood_v2_Preprint.pdf` and `paper/Flood_v2_arXiv_Source.tar.gz`; main text ends on page 10.
- Release-builder baseline commit: `24ddfe9`; 24 tests, citation/reproduction checks, hashes, and public-safety validation passed.
- README, release notes, CFF, Zenodo metadata, PDF metadata, and licensing are synchronized for `2.0.0-preprint`.

## 未做 / 下一步
- Run methodology/adversarial reviews and the read-only C3 inclusion gate.
- Freeze the reviewed commit and rerun clean source-bundle/release verification.
- Stop for user confirmation before any public tag, release, Zenodo deposit, or arXiv action.

## 关键约束 / 红线
- Keep the active Flood/C3 work isolated and read-only from paper work.
- Exclude FOG and unsealed C3 evidence by default.
- Do not claim total-compute advantage or population-level generality.
- No tag, release, Zenodo deposit, or deployment without user confirmation.

## 关键路径 / 文件
- Design: `docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md`
- Branch: `agent/flood-v2-preprint`
