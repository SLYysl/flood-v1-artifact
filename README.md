# Flood controlled-overlap preprint and artifact

This repository accompanies **“Flood: Shifting Verified Work Before Task
Reveal Under Controlled Overlap,” version 2.0.0-preprint (August 2026)** by
ShiLin Yin.

[Read the v2 preprint PDF](paper/Flood_v2_Preprint.pdf) ·
[Download the v2 arXiv source bundle](paper/Flood_v2_arXiv_Source.tar.gz) ·
[Zenodo DOI: 10.5281/zenodo.22004500](https://doi.org/10.5281/zenodo.22004500) ·
[Read the frozen protocol](protocol/shifted_overlap_v1_1.md)

## Primary claim

Given a finite candidate task space before reveal, Flood executes candidate
branches in isolated environments, admits only verified receipts, and matches
an admitted receipt after task reveal. An unmatched task uses the same cold
fallback as the Cold arm.

In one frozen synthetic family, overlap between that candidate space and the
revealed tasks was controlled at 100%, 50%, and 0%. Across three generator
seeds and 48 paired records per condition, the released data reproduce:

| Overlap | Useful hits | Cold-minus-Flood post-reveal task-step advantage |
|---:|---:|---:|
| 100% | 48 | 103 |
| 50% | 24 | 53 |
| 0% | 0 | 0 |

This is a descriptive mechanism result. Useful reuse and post-reveal task-step
advantage disappeared when the candidate space contained none of the revealed
tasks. It is not a population-level inference, a general agent-effectiveness
claim, or evidence that Flood predicts future tasks.

## Arm roles and costs

- **Flood64 versus Cold1** asks whether verified pre-reveal execution shifts
  work off the post-reveal path when candidate overlap exists.
- **OnDemand64 versus Cold1** measures a width-matched post-reveal search
  strategy; it is a diagnostic comparison, not the primary causal contrast.
- All three arms completed 48/48 records in every condition, so this study does
  not show a final-success advantage.

Physical accounting charges each shared pre-reveal inventory once per seed:
12,564 calls and 13,224,526 accounted tokens. Full-charge accounting assigns
that inventory to every condition: 18,708 calls and 19,701,942 tokens. **Flood
does not demonstrate a total-compute advantage.** At zero overlap the cold
fallback preserved success and task steps, but the pre-reveal inventory still
consumed compute.

## Reproduce and validate

Python 3 is the only analysis requirement. No package install, API key,
database, or cloud call is needed.

```bash
python3 scripts/reproduce_shifted.py --check
python3 scripts/build_shifted_figures.py --check
python3 scripts/check_citations.py
python3 scripts/build_v2_release.py --check
python3 -m unittest discover -s tests -v
python3 scripts/validate_public_release.py
shasum -a 256 -c paper/SHA256SUMS
```

To print the full controlled-overlap report:

```bash
python3 scripts/reproduce_shifted.py --json
```

The repository reproduces the public analysis from sanitized records. It does
not reconstruct private provider execution end to end. Raw prompts and model
responses, request identifiers, credentials, host paths, private fixtures, and
private Harness source are intentionally excluded.

## Repository map

- `artifact/shifted_overlap_v1_1/`: sanitized 144-row observation matrix,
  three seed summaries, public preregistration, locked report, identities, and
  file manifest.
- `scripts/reproduce_shifted.py`: independent standard-library recomputation
  of estimands, arm totals, decision requirements, and both compute conventions.
- `paper/claim_evidence_ledger.csv`: claim-to-evidence map.
- `paper/citation_audit.md`: primary-page verification for all cited work.
- `paper/Flood_v2_Preprint.pdf`: deterministic compiled manuscript.
- `paper/Flood_v2_arXiv_Source.tar.gz`: dependency-complete deterministic
  source bundle.
- `paper/SHA256SUMS`: hashes for retained v1 and new v2 paper assets.

## Primary evidence identity

- Preregistration SHA-256:
  `98a9f689473a6ac5fbfb603bcc08dbb2bc75734285d657485fd45f80010b3b78`
- Aggregate report SHA-256:
  `070f3344c4c6b46101c67678f6ee5e1cc941b8310d38fc6e82efb93c3491aaa8`
- Aggregate evidence identity:
  `52328b48d3a384267b3e43ac54c63a9278bf169917d002ec53146a4ba85bbd69`
- Frozen implementation commit:
  `6483dadb297bcadb2422fe268987b0d50df1cc1c`
- Frozen terminal: `DEVELOPMENT_FLOOD_CAUSAL_EXPLANATION_SURVIVES`
- Boundary flags: `formal_evidence=false`, `fog_integration=false`

## Fixed-future v1 secondary replication

The earlier fixed-future artifact remains available and unchanged:
[v1 PDF](paper/Flood_Preprint.pdf),
[v1 arXiv source](paper/Flood_arXiv_Source.tar.gz), and
[`protocol/fixed_future_v1.md`](protocol/fixed_future_v1.md). Its frozen result
was 48 useful hits and 104 Cold-minus-Flood post-reveal task steps. It is
secondary evidence because it did not control overlap at 100%, 50%, and 0%.

V1 identity is retained as preregistration SHA-256
`0090e229779f117a83411e2b6432c91e09ecf7b5091f406c7a2c70116f75ca7e`,
aggregate report SHA-256
`8b76be0b5be6d170b8206bfcfe45e889f4b490112573f0dcafb80ff43429eecc`,
and implementation commit `b90b429a175b60c209823a5470b49711734baf07`.

## Release and license status

Version `v2.0.0-preprint` was published as a
[GitHub Release](https://github.com/SLYysl/flood-v1-artifact/releases/tag/v2.0.0-preprint)
on 19 August 2026, providing its first public timestamp. Zenodo ingested that
release as [record 22004500](https://zenodo.org/records/22004500), with version
DOI [`10.5281/zenodo.22004500`](https://doi.org/10.5281/zenodo.22004500).
The arXiv source bundle remains byte-identical to the release asset.

The manuscript, public data, protocols, README, release notes, generated
figures, and review documents are CC BY 4.0. Python scripts, tests, and
reference code are MIT licensed. See [LICENSE.md](LICENSE.md).

## Author

ShiLin Yin, Independent Researcher.

Contact: syin31437@gmail.com
