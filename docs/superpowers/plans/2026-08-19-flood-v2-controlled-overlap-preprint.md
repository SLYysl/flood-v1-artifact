# Flood v2 Controlled-Overlap Preprint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a public-safe, independently reproducible Flood v2 artifact and a 10--12 page English systems preprint centered on the sealed 100%/50%/0% controlled-overlap result.

**Architecture:** Preserve the v1 fixed-future release byte-for-byte while adding a sibling shifted-overlap artifact. A one-way allowlist exporter reads one explicitly supplied sealed aggregate, emits only approved public fields, and records cryptographic provenance without paths or raw execution payloads. A separate standard-library reproducer recomputes every reported v2 result from the sanitized files; generated LaTeX tables and figures consume only that public reproducer output.

**Tech Stack:** Python 3.9 standard library, `unittest`, CSV/JSON/SHA-256, LaTeX with Tectonic, BibTeX/natbib, GitHub Release metadata, Zenodo metadata.

---

## File map

New files:

- `paper/PAPER_CONFIGURATION.md`: frozen paper configuration approved through the design spec.
- `artifact/shifted_overlap_v1_1/evidence_identity.json`: public aggregate, cohort, preregistration, implementation, and statistics identities.
- `artifact/shifted_overlap_v1_1/per_observation_results.csv`: 144 paired observation rows with no world, request, prompt, or provider identifiers.
- `artifact/shifted_overlap_v1_1/per_seed_summaries.json`: per-seed/condition arm and compute summaries plus ordinary rejection counts.
- `artifact/shifted_overlap_v1_1/public_preregistration.json`: public allowlist view of the frozen v1.1 preregistration.
- `artifact/shifted_overlap_v1_1/reported_results.json`: locked expected output of the independent reproducer.
- `artifact/shifted_overlap_v1_1/public_manifest.json`: byte counts and SHA-256 digests for the five public evidence files.
- `protocol/shifted_overlap_v1_1.md`: operational protocol, estimands, rules, arm roles, and evidence boundaries.
- `scripts/export_shifted_snapshot.py`: one-way allowlist exporter; never stores or prints its source path.
- `scripts/reproduce_shifted.py`: independent public analysis and rule evaluation.
- `scripts/build_shifted_figures.py`: emits deterministic LaTeX macros, table rows, and the data-driven primary figure.
- `scripts/check_citations.py`: offline citation-key and bibliography completeness checker.
- `scripts/build_v2_release.py`: deterministic manuscript/source-bundle/hash builder.
- `tests/test_shifted_export.py`: exporter allowlist and blocked-field tests.
- `tests/test_shifted_reproduction.py`: matrix, estimand, causal-rule, arm, and compute regression tests.
- `tests/test_shifted_figures.py`: generated-value and source-data binding tests.
- `tests/test_citations.py`: citation orphan and duplicate-key tests.
- `tests/test_v2_release.py`: source-bundle, path, statement, and filename tests.
- `paper/source/generated/shifted_results.tex`: generated numeric macros and table rows.
- `paper/source/generated/shifted_figure.tex`: generated two-panel primary result figure.
- `paper/source/figures/flood_mechanism.tex`: compact mechanism diagram.
- `paper/source/sections/01_introduction.tex` through `08_statements.tex`: rewritten v2 main text.
- `paper/source/appendices/a_fixed_future.tex`, `b_rules_and_seeds.tex`, and `c_artifact.tex`: bounded appendices.
- `paper/claim_evidence_ledger.csv`: claim-to-data or claim-to-citation traceability.
- `paper/citation_audit.md`: live URL/DOI verification record.
- `LICENSE.md`, `LICENSES/CC-BY-4.0.txt`, and `LICENSES/MIT.txt`: path-level license map and license texts.
- `.zenodo.json`: Zenodo release metadata.
- `reviews/methodology_review.md` and `reviews/devils_advocate_review.md`: independent review records for the same PDF/commit.

Modified files:

- `docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md`: mark the reviewed design approved.
- `CURRENT_STATE.md`: track implementation and the final user release gate.
- `scripts/validate_public_release.py`: verify every public manifest and scan generated source bundles.
- `tests/test_public_safety.py`: add v2 manifest and bundle assertions.
- `paper/source/main.tex`, `preamble.tex`, `metadata.tex`, and `references.bib`: v2 structure, metadata, citations, and generated inputs.
- `README.md`, `CITATION.cff`, and `RELEASE_NOTES.md`: v2-first documentation while preserving v1 history.
- `.gitignore`: ignore LaTeX intermediates without ignoring release assets.

Existing `artifact/`, `scripts/reproduce.py`, `tests/test_reproduction.py`, `protocol/fixed_future_v1.md`, and tag `v1.0.0-arxiv` remain intact as the fixed-future v1 record.

### Task 1: Freeze the implementation configuration

**Files:**
- Create: `paper/PAPER_CONFIGURATION.md`
- Modify: `docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md`
- Modify: `CURRENT_STATE.md`

- [x] **Step 1: Record the approved paper configuration**

Write these exact decisions in `paper/PAPER_CONFIGURATION.md`:

```markdown
# Flood v2 Paper Configuration

- Paper type: controlled experimental systems paper
- Field: AI agents and execution-grounded agent systems
- Target: arXiv preprint; no venue-specific acceptance claim
- Working title: Flood: Shifting Verified Work Before Task Reveal Under Controlled Overlap
- Citation style: numeric, order of appearance (`unsrtnat`)
- Language: English
- Abstract: English only, 150--250 words
- Output: LaTeX source, independently compiling source bundle, and PDF
- Main-text target: 10--12 pages from Introduction through Limitations and Discussion
- Primary evidence: sealed shifted-overlap v1.1 aggregate, three generator seeds
- Secondary evidence: fixed-future v1 three-seed replication in the appendix
- Evidence class: development evidence; `formal_evidence=false`
- Excluded: FOG, DMN, unsealed C3, general effectiveness, total-compute advantage, and population-level inference
```

- [x] **Step 2: Mark the design approved and checkpoint execution**

Change the spec status to `user-approved; implementation in progress`. Update `CURRENT_STATE.md` so its next gate is the public artifact and manuscript build, not design approval.

- [x] **Step 3: Verify only configuration files changed**

Run these separately:

```bash
git diff --check
git status --short
```

Expected: no whitespace errors; only the configuration, spec status, checkpoint, and this plan are changed.

- [x] **Step 4: Commit**

```bash
git add paper/PAPER_CONFIGURATION.md CURRENT_STATE.md docs/superpowers/specs/2026-08-19-flood-v2-controlled-overlap-preprint-design.md docs/superpowers/plans/2026-08-19-flood-v2-controlled-overlap-preprint.md
git commit -m "docs: approve Flood v2 implementation plan"
```

### Task 2: Implement the allowlist exporter with tests

**Files:**
- Create: `scripts/export_shifted_snapshot.py`
- Create: `tests/test_shifted_export.py`

- [x] **Step 1: Write the failing exporter tests**

The test builds an in-memory three-seed by three-condition by sixteen-position aggregate and asserts:

```python
class ShiftedExportTests(unittest.TestCase):
    def test_export_has_exact_public_files_and_144_rows(self):
        exported = export_snapshot(self.source_path, self.output_dir)
        self.assertEqual(set(exported), {
            "evidence_identity.json",
            "per_observation_results.csv",
            "per_seed_summaries.json",
            "public_preregistration.json",
            "reported_results.json",
            "public_manifest.json",
        })
        with (self.output_dir / "per_observation_results.csv").open(newline="", encoding="utf-8") as handle:
            self.assertEqual(len(list(csv.DictReader(handle))), 144)

    def test_export_drops_private_and_execution_identifiers(self):
        export_snapshot(self.source_path, self.output_dir)
        serialized = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(self.output_dir.iterdir())
            if path.suffix in {".json", ".csv"}
        )
        for forbidden in (
            "source_report_path", "t0_world_id", "revealed_world_id",
            "request_id", "prompt", "/" + "Users" + "/",
            "flood-harness" + "/.worktrees",
        ):
            self.assertNotIn(forbidden, serialized)
```

- [x] **Step 2: Run the tests to verify failure**

Run: `python3 -m unittest tests.test_shifted_export -v`

Expected: import failure because `scripts.export_shifted_snapshot` does not exist.

- [x] **Step 3: Implement the exporter**

Expose this interface and fail closed on any shape mismatch:

```python
PUBLIC_CONDITIONS = ("overlap_100", "overlap_50", "overlap_0")
PUBLIC_SEEDS = ("fals_seed_01", "fals_seed_02", "fals_seed_03")
PUBLIC_ARMS = ("flood", "on_demand", "cold")

def export_snapshot(source_path: Path, output_dir: Path) -> tuple[str, ...]:
    """Export exact public fields from one sealed v1.1 aggregate."""

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-aggregate", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    export_snapshot(args.source_aggregate, args.output_dir)
    print("PASS: wrote allowlisted shifted-overlap snapshot")
    return 0
```

The observation CSV uses one paired row per `(condition, seed_id, position)` and exactly these columns:

```text
condition,seed_id,position,original_execution_index,origin,flood_hit_class,
flood_final_success,flood_post_reveal_calls,flood_post_reveal_task_steps,
flood_post_reveal_tokens,flood_failed_probes,
on_demand_final_success,on_demand_post_reveal_calls,
on_demand_post_reveal_task_steps,on_demand_post_reveal_tokens,
on_demand_failed_probes,cold_final_success,cold_post_reveal_calls,
cold_post_reveal_task_steps,cold_post_reveal_tokens,cold_failed_probes
```

Do not serialize world IDs, request IDs, source paths, raw calls, receipts, prompts, completion times, or provider payloads. Compute the source report SHA-256 from bytes, and record the known aggregate identity from its parent directory name without recording the directory path.

- [x] **Step 4: Run exporter tests**

Run: `python3 -m unittest tests.test_shifted_export -v`

Expected: all exporter tests pass.

- [x] **Step 5: Commit**

```bash
git add scripts/export_shifted_snapshot.py tests/test_shifted_export.py
git commit -m "feat: add public-safe shifted snapshot exporter"
```

### Task 3: Export the sealed public snapshot

**Files:**
- Create: `artifact/shifted_overlap_v1_1/*`

- [x] **Step 1: Run the exporter once against the exact sealed aggregate**

Run `scripts/export_shifted_snapshot.py` with the exact read-only sealed aggregate as `--source-aggregate` and `artifact/shifted_overlap_v1_1` as `--output-dir`. Do not copy the source report, do not print its path, and do not modify its checkout.

Expected stdout: `PASS: wrote allowlisted shifted-overlap snapshot`.

- [x] **Step 2: Verify fixed identities and headline values**

Run:

```bash
python3 - <<'PY'
import csv, json
from pathlib import Path
root = Path("artifact/shifted_overlap_v1_1")
with (root / "per_observation_results.csv").open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
locked = json.loads((root / "reported_results.json").read_text(encoding="utf-8"))
assert len(rows) == 144
assert [item["useful_hits"] for item in locked["conditions"]] == [48, 24, 0]
assert [item["step_advantage"] for item in locked["conditions"]] == [103, 53, 0]
assert locked["compute"]["physical"]["calls"] == 12564
assert locked["compute"]["physical"]["accounted_tokens"] == 13224526
print("PASS: shifted snapshot identities and headline values")
PY
```

- [x] **Step 3: Scan the exported bytes for blocked material**

Run: `python3 scripts/validate_public_release.py`

Expected after Task 6 updates the validator: a full pass. At this task, run an interim recursive search for absolute home paths, raw identifier field names, credential shapes, and active-checkout names; expect no matches.

- [x] **Step 4: Commit**

```bash
git add artifact/shifted_overlap_v1_1
git commit -m "data: add sanitized controlled-overlap evidence"
```

### Task 4: Implement independent shifted-overlap reproduction

**Files:**
- Create: `scripts/reproduce_shifted.py`
- Create: `tests/test_shifted_reproduction.py`
- Create: `protocol/shifted_overlap_v1_1.md`

- [x] **Step 1: Write failing regression tests**

Tests call `reproduce()` and assert exact outputs:

```python
def test_headline_overlap_pattern(self):
    results = reproduce()
    self.assertEqual(
        [(item["useful_hits"], item["step_advantage"]) for item in results["conditions"]],
        [(48, 103), (24, 53), (0, 0)],
    )

def test_arm_summaries_and_compute(self):
    results = reproduce()
    self.assertEqual(
        [item["flood"]["post_reveal_task_steps"] for item in results["conditions"]],
        [41, 91, 144],
    )
    self.assertEqual(
        [item["cold"]["post_reveal_task_steps"] for item in results["conditions"]],
        [144, 144, 144],
    )
    self.assertEqual(results["compute"]["physical"], {
        "calls": 12564,
        "accounted_tokens": 13224526,
        "reserved_tokens": 16081920,
    })
    self.assertEqual(results["compute"]["full_charge_sum"]["calls"], 18708)

def test_all_preregistered_numeric_rules_pass(self):
    results = reproduce()
    self.assertEqual(len(results["causal_rules"]), 6)
    self.assertTrue(all(item["passed"] for item in results["causal_rules"]))
    self.assertEqual(results["outside_negative_transfer_count"], 0)
    self.assertTrue(results["all_useful_hits_receipt_bound"])
```

- [x] **Step 2: Run tests to verify failure**

Run: `python3 -m unittest tests.test_shifted_reproduction -v`

Expected: import failure because `scripts.reproduce_shifted` does not exist.

- [x] **Step 3: Implement exact estimands and rules**

Implement:

```python
def useful_hit(row: dict[str, object]) -> int:
    return int(row["flood_hit_class"] != "miss")

def step_advantage(row: dict[str, object]) -> int:
    return int(row["cold_post_reveal_task_steps"]) - int(
        row["flood_post_reveal_task_steps"]
    )

def outside_negative_transfer(row: dict[str, object]) -> int:
    return int(
        row["origin"] == "outside"
        and row["cold_final_success"] is True
        and row["flood_final_success"] is False
    )

def reproduce() -> dict[str, object]:
    """Recompute all locked v2 results from public sanitized files only."""
```

Require the exact 144-key matrix, canonical condition/seed/position order, exact 100/50/0 origin pattern, three arm outcomes per row, no duplicate rows, no missing data, and no outlier path. Derive the six rules mechanically in manifest order. Count every evidence-valid record; do not drop final failures. Derive physical compute by charging shared T0 once per seed, and derive full-charge compute by charging it once per condition.

- [x] **Step 4: Add CLI lock comparison**

Support:

```text
python3 scripts/reproduce_shifted.py --json
python3 scripts/reproduce_shifted.py --check
```

`--check` compares the recomputed object byte-semantically with `reported_results.json` and prints `PASS: shifted-overlap locked report matches recomputation`.

- [x] **Step 5: Write the public protocol**

Document the 3 seeds, 16 positions, Latin-square condition order, 100/50/0 origin construction, three arms, receipt admission, `U(c)`, `A(c)`, `N`, seven preregistered requirements, ordinary-rejection policy, integrity-abort policy, physical/full-charge compute, exact evidence identities, and the analysis-only reproduction boundary. State that the public artifact cannot rerun private provider execution.

- [x] **Step 6: Run v1 and v2 reproduction tests**

Run: `python3 -m unittest tests.test_reproduction tests.test_shifted_reproduction -v`

Expected: all tests pass, preserving v1 values and matching all v2 locked values.

- [x] **Step 7: Commit**

```bash
git add scripts/reproduce_shifted.py tests/test_shifted_reproduction.py protocol/shifted_overlap_v1_1.md
git commit -m "feat: reproduce controlled-overlap results"
```

### Task 5: Generate data-bound tables and figures

**Files:**
- Create: `scripts/build_shifted_figures.py`
- Create: `tests/test_shifted_figures.py`
- Create: `paper/source/generated/shifted_results.tex`
- Create: `paper/source/generated/shifted_figure.tex`
- Create: `paper/source/figures/flood_mechanism.tex`

- [x] **Step 1: Write the failing generation test**

```python
def test_generated_tex_contains_locked_descriptive_values(self):
    with tempfile.TemporaryDirectory() as directory:
        results_path, figure_path = build_outputs(Path(directory))
        results = results_path.read_text(encoding="utf-8")
        figure = figure_path.read_text(encoding="utf-8")
        for value in ("48", "24", "0", "103", "53"):
            self.assertIn(value, results + figure)
        self.assertIn("Sealed descriptive totals", figure)
```

- [x] **Step 2: Run the test to verify failure**

Run: `python3 -m unittest tests.test_shifted_figures -v`

Expected: import failure because the figure builder does not exist.

- [x] **Step 3: Implement deterministic LaTeX generation**

`build_outputs(output_dir)` calls `reproduce()` and writes:

- macros for `\UsefulHitsHundred`, `\UsefulHitsFifty`, `\UsefulHitsZero`;
- macros for `\StepAdvHundred`, `\StepAdvFifty`, `\StepAdvZero`;
- complete arm/outcome and compute table rows;
- a two-panel TikZ bar figure with exact numeric labels, Okabe--Ito blue/orange plus distinct fill patterns, overlap ordered 100/50/0, and caption text `Sealed descriptive totals; no continuous fit is inferred.`

The static mechanism figure contains only six nodes: pre-reveal candidate execution, verified receipt, reveal, match, useful reuse, and Cold fallback.

- [x] **Step 4: Generate and test**

Run:

```bash
python3 scripts/build_shifted_figures.py --check
python3 -m unittest tests.test_shifted_figures -v
```

Expected: generated files match committed files exactly and tests pass.

- [x] **Step 5: Commit**

```bash
git add scripts/build_shifted_figures.py tests/test_shifted_figures.py paper/source/generated paper/source/figures/flood_mechanism.tex
git commit -m "feat: generate controlled-overlap paper figures"
```

### Task 6: Extend public safety, licensing, and metadata

**Files:**
- Modify: `scripts/validate_public_release.py`
- Modify: `tests/test_public_safety.py`
- Create: `LICENSE.md`
- Create: `LICENSES/CC-BY-4.0.txt`
- Create: `LICENSES/MIT.txt`
- Create: `.zenodo.json`
- Modify: `CITATION.cff`

- [x] **Step 1: Write failing public-safety tests**

Add assertions that both public manifests verify, every manifest path remains under its declared artifact root, the v2 CSV header is exact, the v2 source bundle contains no absolute path, and release code files carry an SPDX MIT identifier.

- [x] **Step 2: Run the test to verify failure**

Run: `python3 -m unittest tests.test_public_safety -v`

Expected: failure because only the v1 manifest is currently discovered and license metadata is absent.

- [x] **Step 3: Generalize manifest verification**

Replace the single hard-coded manifest with discovery of:

```python
MANIFESTS = (
    ROOT / "artifact" / "public_manifest.json",
    ROOT / "artifact" / "shifted_overlap_v1_1" / "public_manifest.json",
)
```

Keep path traversal fail-closed. Scan tar members as names and decoded text where applicable. Preserve every existing blocked pattern and add `source_report_path`, `t0_world_id`, `revealed_world_id`, and `source-aggregate` as blocked strings in released data files while allowing the exporter source code to name its CLI flag.

- [x] **Step 4: Add exact license mapping and release metadata**

Set:

```text
CC BY 4.0: manuscript, README, protocol, public JSON/CSV data, reviews
MIT: scripts, tests, generated-code tooling
```

Use title `Flood: Shifting Verified Work Before Task Reveal Under Controlled Overlap`, version `2.0.0-preprint`, author `ShiLin Yin`, repository `https://github.com/SLYysl/flood-v1-artifact`, and record-level Zenodo license `cc-by-4.0`. Do not insert a DOI before Zenodo mints one.

- [x] **Step 5: Run safety checks**

Run:

```bash
python3 -m unittest tests.test_public_safety -v
python3 scripts/validate_public_release.py
```

Expected: both commands pass and report both manifests.

- [x] **Step 6: Commit**

```bash
git add scripts/validate_public_release.py tests/test_public_safety.py LICENSE.md LICENSES .zenodo.json CITATION.cff
git commit -m "chore: add v2 public safety and licensing"
```

### Task 7: Verify the related-work corpus and build the claim ledger

**Files:**
- Modify: `paper/source/references.bib`
- Create: `paper/citation_audit.md`
- Create: `paper/claim_evidence_ledger.csv`
- Create: `scripts/check_citations.py`
- Create: `tests/test_citations.py`

- [x] **Step 1: Verify every retained source against a primary page**

Use official arXiv abstract pages, proceedings pages, or publisher DOI records. Cover exactly these comparison groups:

1. speculative execution and speculative tool execution;
2. planning, reflection, and experiential agent methods;
3. test-time compute and parallel sampling;
4. world models and anticipatory/proactive computation;
5. execution-grounded and verifiable agents.

Retain an existing BibTeX entry only when its title, author list, year, and identifier resolve. Remove any unresolved entry. Record the verification URL and checked date in `paper/citation_audit.md`; paraphrase source claims and quote no more than necessary.

- [x] **Step 2: Write failing offline citation tests**

```python
def test_every_citation_key_resolves_once(self):
    report = audit_citations(SOURCE_DIR)
    self.assertEqual(report["missing_keys"], [])
    self.assertEqual(report["duplicate_keys"], [])
    self.assertEqual(report["uncited_bibliography_keys"], [])

def test_claim_ledger_has_no_unresolved_rows(self):
    rows = load_claim_ledger(ROOT / "paper" / "claim_evidence_ledger.csv")
    self.assertTrue(rows)
    self.assertTrue(all(row["status"] == "verified" for row in rows))
```

- [x] **Step 3: Implement the checker and claim ledger**

The checker parses `\cite{...}`/`\citep{...}`/`\citet{...}` and BibTeX entry keys without third-party dependencies. The ledger columns are:

```text
claim_id,section,claim_type,claim_summary,evidence_pointer,status
```

Use `claim_type=internal` for released-data claims and `claim_type=external` for literature claims. Every row must point to a released file/field or verified citation key.

- [x] **Step 4: Run citation checks**

Run these separately:

```bash
python3 -m unittest tests.test_citations -v
python3 scripts/check_citations.py
```

Expected: zero missing, duplicate, unresolved, or orphaned citations and zero unresolved ledger rows.

- [x] **Step 5: Commit**

```bash
git add paper/source/references.bib paper/citation_audit.md paper/claim_evidence_ledger.csv scripts/check_citations.py tests/test_citations.py
git commit -m "docs: verify Flood v2 citation corpus"
```

### Task 8: Rewrite the manuscript around the controlled-overlap claim

**Files:**
- Modify: `paper/source/main.tex`
- Modify: `paper/source/preamble.tex`
- Modify: `paper/source/metadata.tex`
- Create/replace: `paper/source/sections/01_introduction.tex`
- Create/replace: `paper/source/sections/02_related_work.tex`
- Create/replace: `paper/source/sections/03_mechanism.tex`
- Create/replace: `paper/source/sections/04_experimental_design.tex`
- Create/replace: `paper/source/sections/05_results.tex`
- Create/replace: `paper/source/sections/06_reliability_negative.tex`
- Create/replace: `paper/source/sections/07_limitations_discussion.tex`
- Create/replace: `paper/source/sections/08_statements.tex`
- Create: `paper/source/appendices/a_fixed_future.tex`
- Create: `paper/source/appendices/b_rules_and_seeds.tex`
- Create: `paper/source/appendices/c_artifact.tex`
- Delete: obsolete v1-only section and table inputs no longer referenced by `main.tex`

- [x] **Step 1: Replace the title and abstract**

Use the frozen working title. The 150--250 word abstract must state the candidate-space assumption, verified receipt mechanism, three controlled overlap conditions, `48/24/0`, `103/53/0`, the zero-overlap boundary, three-seed/synthetic limitation, and no total-compute advantage. It must not say Flood predicts the future.

- [x] **Step 2: Write the eight-section main text to fixed budgets**

Use these approximate word budgets:

```text
Introduction                         750
Related Work                        850
Flood Mechanism                     700
Experimental Design               1,450
Results                           1,050
Ablations, Reliability, Negative     800
Limitations and Discussion         1,000
Statements                           250
```

The experimental design includes the exact `U(c)`, `A(c)`, and `N` estimands; pairing; inclusion of failure rows; abort behavior; arm roles; Latin-square condition order; shared-versus-full-charge compute; no-outlier policy; and manifest digest. The results section reports all three arms and includes the exact sentence `Flood does not demonstrate a total-compute advantage.`

- [x] **Step 3: Keep the inference boundary identical across prominent surfaces**

The title, abstract, final Introduction paragraph, first Results paragraph, Discussion synthesis, and Conclusion sentence must all describe a sealed descriptive pattern in a frozen synthetic family. None may use `dose-response`, `law`, `scaling relationship`, `knows the future`, `predicts future tasks`, or a population-level significance claim.

- [x] **Step 4: Add bounded appendices and mandatory statements**

Appendix A reports fixed-future v1 as secondary replication only. Appendix B gives the seven preregistered requirements and three per-seed condition orders. Appendix C documents public reproduction without claiming provider-call reproduction.

Statements must include Data and Code Availability, Ethics, CRediT, Funding, Competing Interests, and AI Assistance. The AI statement identifies drafting and code assistance while stating that the author retained responsibility for claims, verification, and release decisions.

- [x] **Step 5: Run the writing-quality scan**

Search and revise throat-clearing, inflated novelty, em-dash overuse, repeated binary contrasts, synonym cycling, and uniform paragraph rhythm. Preserve technical repetition for `pre-reveal`, `post-reveal`, `receipt`, `overlap`, and `task step`.

- [x] **Step 6: Run citation and value scans**

Run:

```bash
python3 scripts/check_citations.py
python3 scripts/reproduce_shifted.py --check
rg -n "dose.?response|scaling relationship|knows the future|predicts future tasks" paper/source
```

Expected: citation and reproduction checks pass; forbidden-claim search returns no manuscript matches.

- [x] **Step 7: Commit**

```bash
git add paper/source paper/claim_evidence_ledger.csv
git commit -m "docs: rewrite Flood around controlled overlap"
```

### Task 9: Build and validate the PDF and arXiv source bundle

**Files:**
- Create: `scripts/build_v2_release.py`
- Create: `tests/test_v2_release.py`
- Modify: `.gitignore`
- Create: `paper/Flood_v2_Preprint.pdf`
- Create: `paper/Flood_v2_arXiv_Source.tar.gz`
- Modify: `paper/SHA256SUMS`

- [x] **Step 1: Write failing release-builder tests**

Tests require the source bundle to contain `main.tex`, all referenced local `.tex`/`.bib` inputs, and no absolute, parent-traversal, `.DS_Store`, temporary, review, or private artifact files. They require the PDF and bundle names to match the spec and every SHA-256 line to verify.

- [x] **Step 2: Run tests to verify failure**

Run: `python3 -m unittest tests.test_v2_release -v`

Expected: failure because v2 release assets and builder do not exist.

- [x] **Step 3: Implement deterministic build and package logic**

The builder:

1. runs `build_shifted_figures.py --check`;
2. runs Tectonic from `paper/source` with `--outdir ../../output`, no shell escape;
3. parses `FLOOD_MAIN_TEXT_END_PAGE=<n>` from the log and requires `10 <= n <= 12`;
4. copies the compiled PDF to `paper/Flood_v2_Preprint.pdf`;
5. creates a gzip tar with sorted names, uid/gid zero, empty owner/group, and fixed mtime;
6. writes SHA-256 for the v1 and v2 PDF/source bundles without deleting v1 assets.

`main.tex` emits `\typeout{FLOOD_MAIN_TEXT_END_PAGE=\thepage}` immediately after Limitations and Discussion and before statements, references, and appendices.

- [x] **Step 4: Build from a clean output directory**

Run from `paper/source`:

```text
tectonic main.tex --outdir ../../output --keep-logs
```

Then run: `python3 scripts/build_v2_release.py --check`

Expected: PDF builds, main-text page gate reports 10--12, source bundle rebuilds byte-identically, and SHA-256 validation passes.

- [x] **Step 5: Run all release tests**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_public_release.py
```

Expected: all v1 and v2 tests pass and the full release scan passes.

- [x] **Step 6: Commit**

```bash
git add scripts/build_v2_release.py tests/test_v2_release.py .gitignore paper/Flood_v2_Preprint.pdf paper/Flood_v2_arXiv_Source.tar.gz paper/SHA256SUMS
git commit -m "build: add verified Flood v2 preprint assets"
```

### Task 10: Update public documentation and metadata

**Files:**
- Modify: `README.md`
- Modify: `RELEASE_NOTES.md`
- Modify: `CITATION.cff`
- Modify: `.zenodo.json`
- Modify: `CURRENT_STATE.md`

- [x] **Step 1: Make v2 the README entry point without erasing v1**

Lead with the controlled-overlap question and the `48/24/0`, `103/53/0` table. Document `python3 scripts/reproduce_shifted.py --check`, full test discovery, public-safety validation, and v2 paper links. Move fixed-future v1 into a clearly labeled secondary section and preserve its evidence identities.

- [x] **Step 2: Write release notes and synchronized metadata**

Set the same title, author, version `2.0.0-preprint`, release year/month, repository URL, keywords, and license in README, CFF, Zenodo JSON, PDF metadata, and release notes. State that DOI is pending until Zenodo ingestion and that the GitHub release is the first public timestamp.

- [x] **Step 3: Update checkpoint to review gate**

Record exact latest commit, PDF/source paths, test command exits, and remaining methodology/devil's-advocate reviews. Keep public release pending user confirmation.

- [x] **Step 4: Commit**

```bash
git add README.md RELEASE_NOTES.md CITATION.cff .zenodo.json CURRENT_STATE.md
git commit -m "docs: prepare Flood v2 public release metadata"
```

### Task 11: Run methodology and adversarial review

**Files:**
- Create: `reviews/methodology_review.md`
- Create: `reviews/devils_advocate_review.md`
- Modify: manuscript/artifact files only when a specific finding requires it

- [x] **Step 1: Apply the C3 appendix gate once, read-only**

Read the live C3 checkpoint and sealed terminal files without pulling, running, modifying, interrupting, or contacting its active Codex. Include a C3 result only if it is sealed, directly tests a paper hypothesis, and uses a comparable unit of analysis. Otherwise record `excluded by design gate`; current width-16 identity or three-fixture candidate-sampling work is insufficient by itself.

- [x] **Step 2: Freeze one review target**

Record the exact Git commit plus SHA-256 of `paper/Flood_v2_Preprint.pdf`, `artifact/shifted_overlap_v1_1/reported_results.json`, and the arXiv source bundle at the top of both review files.

- [x] **Step 3: Perform methodology review**

Check preregistration timing, estimator definitions, pairing, three-seed inference boundary, arm roles, zero-overlap interpretations, compute accounting, missing-data policy, contamination/disjointness evidence, and public reproduction. Every issue includes severity, manuscript location, evidence, and an exact correction.

- [x] **Step 4: Perform devil's-advocate review**

State the strongest alternative explanation, then test for hidden future access, tautological overlap construction, denominator inflation, pseudo-replication, selective baseline reporting, compute concealment, synthetic-family overreach, artifact leakage, and dependence on unreported private execution.

- [x] **Step 5: Resolve every critical finding**

Patch only the affected files, rerun the complete test/build/safety suite, and mark each finding `resolved`, `accepted limitation`, or `disagreed with evidence`. A critical finding cannot remain unresolved.

- [x] **Step 6: Commit**

```bash
git add reviews paper artifact scripts tests README.md CURRENT_STATE.md
git commit -m "review: close Flood v2 publication blockers"
```

### Task 12: Final research-complete verification and remote sync

**Files:**
- Modify: `CURRENT_STATE.md`

- [x] **Step 1: Run the complete clean verification**

Run:

```bash
python3 scripts/reproduce.py --check
python3 scripts/reproduce_shifted.py --check
python3 scripts/build_shifted_figures.py --check
python3 scripts/check_citations.py
python3 scripts/build_v2_release.py --check
python3 -m unittest discover -s tests -v
python3 scripts/validate_public_release.py
git diff --check
```

Expected: every command exits zero.

- [x] **Step 2: Verify release identities**

Run SHA-256 validation for both paper assets and compare `git rev-parse HEAD` with the commit recorded in review files. Verify the source bundle compiles in a new temporary directory with Tectonic and contains no absolute paths. The review-record commit follows the frozen content target only by review/control files, so release-path stability is additionally checked with `git diff --quiet <review-target> HEAD -- <three-reviewed-paths>`.

- [x] **Step 3: Mark research-complete, not distribution-complete**

Update `CURRENT_STATE.md` with the exact verified commit and remaining gate: user confirmation before merge, tag, GitHub Release, or Zenodo-triggering action.

- [x] **Step 4: Commit and push**

```bash
git add CURRENT_STATE.md
git commit -m "chore: record Flood v2 research-complete state"
git push
```

- [x] **Step 5: Stop at the external publication gate**

Report the PDF, source bundle, commit, test evidence, unresolved limitations, and proposed release assets. Do not merge, tag, publish a GitHub Release, trigger Zenodo, or submit to arXiv until the user confirms the exact verified package.
