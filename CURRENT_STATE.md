# CURRENT_STATE — Flood v2 Controlled-Overlap Preprint
> 更新时间: 2026-08-19 01:42 | 线程: implementing the approved paper design

## 目标
- Publish a narrow, reviewer-readable Flood controlled-overlap preprint and public-safe artifact.

## 已做
- Zenodo integration is enabled for the GitHub repository.
- The methodology-tightened design is user-approved.
- The implementation plan is written and the v1 baseline passes 3 tests plus public-safety validation.
- Paper configuration, claim boundary, and release boundary are frozen.

## 未做 / 下一步
- Build and independently reproduce the sanitized shifted-overlap artifact.
- Rewrite and compile the 10--12 page paper from released data.
- Run citation, methodology, adversarial, safety, and source-bundle checks.

## 关键约束 / 红线
- Keep the active Flood/C3 work isolated and read-only from paper work.
- Exclude FOG and unsealed C3 evidence by default.
- Do not claim total-compute advantage or population-level generality.
- No tag, release, Zenodo deposit, or deployment without user confirmation.

## 关键路径 / 文件
- Design: `docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md`
- Branch: `agent/flood-v2-preprint`
