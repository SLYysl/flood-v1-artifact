# Flood v1 public artifact

This repository accompanies the preprint **“Flood: Harness-Multiplied
Executable Futures Before Task Reveal.”** It contains the public-safe data and
standard-library Python needed to recompute the paper's reported results.

[Read the preprint PDF](paper/flood_v1_preprint.pdf) ·
[Download the arXiv source bundle](paper/flood-v1-arxiv-source.tar.gz)

The short version: Flood moves a large, Harness-managed population of logical
workers before task reveal. The reported experiment used 64 logical workers per
generated world. Those workers do not require a model with native subagent
support: the Harness assigns isolated worker identities, candidate lenses,
execution environments, and evidence receipts around one or a few model
backends.

## What this release proves—and what it does not

This artifact independently recomputes the tables, latency summaries,
width-prefix results, and all 65,536 assignments in each exact sign-flip test
from sanitized per-world and per-seed records.

It is **development evidence** for one preregistered, fixed generated future
family. It is not formal evidence, a production benchmark, or an end-to-end
cloud rerun package. In particular:

- final success was 48/48 in Flood, Cold, and OnDemand, so the study does not
  claim a success-rate advantage;
- Flood reduced post-reveal work but used much more total compute than Cold;
- zero misses were observed, so recovery after a wrong prediction was not
  measured;
- always-on local non-interference, shifted/adversarial futures, automatic
  cloud-pulse policy, FOG, and DMN are outside this release;
- raw provider responses, prompts, request identifiers, credentials,
  host-specific paths, and private infrastructure are intentionally excluded.

The complete cloud execution cannot be reconstructed from this repository
alone. The reproducible claim here is narrower: the published aggregate
results can be recomputed and checked from the released sanitized records.

## Reproduce the reported numbers

Python 3 is the only requirement. No database, SQL, package install, API key,
or cloud call is needed.

```bash
python3 scripts/reproduce.py --check
python3 -m unittest discover -s tests -v
python3 scripts/validate_public_release.py
```

To print the recomputed report:

```bash
python3 scripts/reproduce.py --json
```

Expected headline values include:

| Outcome | Flood | Cold | OnDemand |
|---|---:|---:|---:|
| Successful worlds | 48/48 | 48/48 | 48/48 |
| Post-reveal model calls | 40 | 48 | 3,072 |
| Post-reveal task steps | 40 | 144 | 9,213 |
| Post-reveal accounted tokens | 32,728 | 39,189 | 3,252,907 |
| Total attempted calls | 3,112 | 48 | 3,072 |

## Repository map

- `artifact/per_world_results.csv`: 144 arm-level rows: three seeds × 16
  positions × three conditions.
- `artifact/per_seed_summaries.json`: sanitized compute, failure, hit, and
  width-prefix summaries.
- `artifact/preregistration_manifest.json`: frozen study configuration and seed
  commitments.
- `artifact/reported_results.json`: locked public result expected from
  recomputation.
- `artifact/public_manifest.json`: file sizes, SHA-256 digests, and source
  evidence identities.
- `scripts/reproduce.py`: independent analysis and exact-test implementation.
- `scripts/validate_public_release.py`: artifact-integrity and public-safety
  checks.
- `protocol/fixed_future_v1.md`: experimental and statistical protocol in
  plain language.
- `reference_runner/README.md`: boundary of the released analysis runner.
- `paper/`: arXiv-ready source and compiled preprint.

## Evidence identity

- Preregistration SHA-256:
  `0090e229779f117a83411e2b6432c91e09ecf7b5091f406c7a2c70116f75ca7e`
- Aggregate report SHA-256:
  `8b76be0b5be6d170b8206bfcfe45e889f4b490112573f0dcafb80ff43429eecc`
- Frozen implementation commit:
  `b90b429a175b60c209823a5470b49711734baf07`
- Frozen terminal:
  `DEVELOPMENT_FLOOD_EFFECT_REPLICATION_SUPPORTED`
- Boundary flags: `formal_evidence=false`, `fog_integration=false`

## Author

ShiLin Yin, Independent Researcher<br>
Contact: syin31437@gmail.com

No license is granted in this initial release. Citation metadata is provided in
`CITATION.cff`.
