# Flood v2 Controlled-Overlap Preprint and Public Release Design

> Status: revised after methodology review; awaiting final user approval
>
> Date: 2026-08-19
>
> Workspace: this independent public-artifact repository

## 1. Goal

Produce a public, reviewer-readable, 10--12 page Flood systems paper whose
empirical spine is the sealed shifted-overlap study. Publish the paper, an
arXiv-ready source bundle, and a public-safe reproduction artifact as GitHub
release `v2.0.0-preprint`. The enabled Zenodo integration is intended to archive
that release and assign a DOI; external archival is not part of scientific
validation.

Writing and release work stays in this repository. It must not modify, import,
symlink, execute, or otherwise depend on the active Flood or FOG development
worktrees.

## 2. Primary claim

The paper makes one empirical claim:

> In a frozen synthetic task family with a candidate task space available before
> reveal, Flood converts verified, receipt-bound pre-reveal execution into work
> that reduces task steps after reveal when revealed tasks match that space.
> Across the sealed 100%, 50%, and 0% overlap conditions, the measured benefit
> decreased and reached zero at zero overlap.

The paper describes the observed `100% -> 50% -> 0%` result as a **descriptive
monotone overlap--response pattern**. It does not extrapolate beyond these three
controlled conditions.

### 2.1 Supporting observations

- Useful hits across the three overlap conditions are `48 / 24 / 0`.
- Flood-minus-Cold post-reveal task-step advantage is `103 / 53 / 0`.
- The zero-overlap condition records no useful hit, which marks the tested
  mechanism boundary.
- The separate outside-negative-transfer diagnostic is zero under the frozen
  fallback and accounting rules. This is not a claim that zero-overlap
  speculation has no downside: Flood still incurs additional total compute.
- The earlier fixed-future, three-seed replication provides secondary evidence
  that receipt-bound pre-execution can shift work before reveal when the
  revealed worlds are fully covered.

### 2.2 Explicit non-claims

The paper does not claim:

- a total-compute, total-call, token, or economic advantage;
- a demonstrated end-to-end latency advantage;
- prediction of arbitrary future tasks;
- effectiveness outside the frozen synthetic task family;
- production readiness, general runtime qualification, or formal external
  validity;
- FOG, DMN, reminder retrieval, or shared-world-map effectiveness;
- a strong comparison against modern planning, reflection, or adaptive
  test-time-compute agents that was not run in the sealed experiment.

## 3. Research question, preregistration, and estimands

### 3.1 Research question

Given a candidate task space available before reveal, can verified speculative
execution shift useful work to before reveal, and does that shifted work
disappear when controlled overlap with revealed tasks disappears?

### 3.2 Preregistered decision rules and observed outcomes

The sealed v1.1 preregistration manifest has SHA-256
`98a9f689473a6ac5fbfb603bcc08dbb2bc75734285d657485fd45f80010b3b78`.
It was frozen before execution, and the sealed aggregate report binds its
`preregistration_manifest_sha256` field to that same digest. Before the sealed
results existed, the manifest named these seven requirements:

- `ZERO_OVERLAP_USEFUL_HITS_ZERO`;
- `USEFUL_HITS_NONINCREASING`;
- `USEFUL_HITS_ENDPOINT_STRICT`;
- `STEP_ADVANTAGE_NONINCREASING`;
- `STEP_ADVANTAGE_ENDPOINT_STRICT`;
- `OUTSIDE_NEGATIVE_TRANSFER_ZERO`;
- `ALL_USEFUL_HITS_RECEIPT_BOUND`.

The monotonicity requirements were therefore preregistered; they are not
post-hoc hypotheses inferred from the final table. The sequences `48/24/0` and
`103/53/0` are observed outcomes. The paper must say that those outcomes
satisfied the preregistered rules, not describe the numeric sequences themselves
as preregistered hypotheses. It must not create a new endpoint or retroactively
replace the sealed terminal.

### 3.3 Exact metric definitions

Let `c` index overlap condition, `s` the three frozen generator seeds, and `p`
the 16 paired world positions within a seed and condition. Each condition thus
contains 48 evidence-valid paired records.

For Flood hit class `H(c,s,p)`, define:

```text
useful_hit(c,s,p) = 1[H(c,s,p) != MISS]
U(c) = sum_s sum_p useful_hit(c,s,p)
```

A useful hit is a mechanically matched completion, checkpoint, or obstacle hit
selected from verified pre-reveal execution receipts. A miss is not useful. The
separate receipt-binding gate requires every counted useful hit to identify a
receipt in the sealed pre-reveal inventory.

Let `S_arm(c,s,p)` be the mechanically accounted post-reveal task steps for an
arm on the same record. Define the primary Flood-minus-Cold step advantage as:

```text
A(c) = sum_s sum_p [S_Cold(c,s,p) - S_Flood(c,s,p)]
```

The subtraction is paired by condition, seed, and world position. Positive
values mean that Flood required fewer post-reveal task steps than Cold. The
reported `103/53/0` values are the three condition-level integer sums; they are
not averages and are not provider-call or token savings.

The outside-negative-transfer diagnostic is:

```text
N = sum_c sum_s sum_p 1[origin(c,s,p) = OUTSIDE
                         and Cold final_success = 1
                         and Flood final_success = 0]
```

`N = 0` means no Cold-success/Flood-failure pair was observed on an outside
world under the frozen rules. It does not measure compute overhead, latency, or
every possible form of negative transfer.

Every evidence-valid paired record enters these sums; no outlier is removed. An
evidence-complete model-output rejection remains an ordinary negative outcome,
and a failed task record is not silently dropped. Evidence-integrity uncertainty
aborts the statistic rather than being imputed.

### 3.4 Role of each arm and comparison

- **Overlap intervention within Flood:** asks the primary mechanism question:
  whether reusable pre-reveal work changes as controlled overlap changes.
- **Flood64 versus Cold1:** supplies the preregistered `A(c)` scale for remaining
  post-reveal task work. Cold1 is a practical single-target baseline and is not
  compute-matched to Flood.
- **Flood64 versus On-demand64:** asks the timing question under the protocol's
  matched broad-exploration width and nominal call budget: what changes when
  broad execution occurs before rather than after reveal? This is a required
  secondary comparison, but it is not an input to `A(c)` or the six numeric
  causal decision rules.
- **On-demand64 versus Cold1:** descriptively exposes the cost and behavior of
  broad reveal-time search; it does not identify Flood's claimed mechanism.

The main tables report all three arms even though the headline advantage uses
Cold. No arm may disappear because it is not part of the headline estimator.

## 4. Paper architecture

### 4.1 Main text

1. **Introduction**
   - Ask whether an agent can complete later-useful verified work before task
     reveal.
   - Define Flood in the smallest terms needed for the experiment.
   - State one primary claim and three contributions that support it: an
     operational receipt-bound mechanism, a controlled shifted-overlap test,
     and an auditable artifact with complete cost and negative-result reporting.
2. **Related Work**
   - Speculative execution.
   - Agent planning and reflection.
   - Test-time compute and parallel sampling.
   - World models and anticipatory computation.
   - Execution-grounded and verifiable agents.
   - End with an explicit comparison between Flood and each category.
3. **Flood Mechanism**
   - Pre-reveal speculation.
   - Execution.
   - Receipt admission.
   - Reveal.
   - Matching.
   - Cold fallback.
   - Define the mechanism without making performance claims.
4. **Experimental Design**
   - Frozen synthetic task family and preregistration identity.
   - Independent variable: overlap at 100%, 50%, and 0%.
   - Conditions: Flood, On-demand, and Cold.
   - The comparison roles and exact estimands in Sections 3.3--3.4.
   - Three seeds and condition-order handling.
   - Shared versus condition-charged resources.
   - Primary metrics and preregistered rules.
   - Contamination, receipt binding, disjointness, cleanup, and replay checks.
   - A paragraph stating what the experiment cannot establish.
5. **Results**
   - Lead with the descriptive overlap--response result.
   - Report success, post-reveal calls, task steps, and tokens for all arms.
   - Report physical and full-charge compute.
   - State verbatim: `Flood does not demonstrate a total-compute advantage.`
6. **Ablations, Reliability, and Negative Results**
   - Replay and receipt-binding checks.
   - Disjointness and contamination controls.
   - Ordinary rejection accounting and admission failures.
   - Relevant failed configurations and mixed evidence.
   - C2/C2R evidence only if it clarifies a mechanism boundary without changing
     the paper's unit of analysis.
7. **Limitations and Discussion**
   - Frozen synthetic family.
   - Three generator seeds; the 16 paired positions within each seed are not
     treated as independent replications.
   - Descriptive interpretation only: no population-level statistical
     generalization from the three conditions by three seeds.
   - No strong planning/reflection baseline.
   - No demonstrated total-compute advantage.
   - Assumed knowledge of a pre-reveal task distribution.
   - Dependence of usefulness on future-task overlap.
8. **Statements**
   - Data and code availability.
   - Ethics declaration.
   - CRediT author contribution.
   - Funding and conflict-of-interest declarations.
   - AI-assistance disclosure.

### 4.2 Appendix

- Fixed-future, three-seed replication.
- Complete causal-rule table.
- Per-seed and per-condition tables.
- Compute-accounting definitions.
- Implementation and public-artifact details.

C3/C2W16 is excluded by default. Completion of its current identity phase is
not a reason to add it. It may enter the appendix only if a sealed live result
directly tests a hypothesis needed by this paper on a comparable unit of
analysis. The present width-16 identity plan and three-fixture candidate-sampling
question do not meet that gate.

## 5. Figures and tables

The main text uses no more than two figures and two core tables.

1. **Mechanism figure:** pre-reveal execution -> receipt admission -> reveal ->
   match or Cold fallback.
2. **Primary results figure:** two aligned panels over overlap 100/50/0:
   useful hits `48/24/0` and task-step advantage `103/53/0`, labeled as sealed
   descriptive totals rather than an inferred continuous relationship.
3. **Design table:** arms, timing, information, execution, and accounting
   boundaries.
4. **Outcome and cost table:** success, post-reveal work, physical compute, and
   full-charge compute.

Figures must be generated from the released data, use a colorblind-safe palette,
remain legible in grayscale, and avoid decorative architecture complexity.

## 6. Public artifact

### 6.1 Proposed file surface

```text
artifact/shifted_overlap_v1_1/
  evidence_identity.json
  per_observation_results.csv
  per_seed_summaries.json
  public_manifest.json
  reported_results.json
  public_preregistration.json
protocol/
  shifted_overlap_v1_1.md
scripts/
  reproduce_shifted.py
  build_shifted_figures.py
tests/
  test_shifted_reproduction.py
  test_public_safety.py
paper/
  Flood_v2_Preprint.pdf
  Flood_v2_arXiv_Source.tar.gz
  SHA256SUMS
```

These are the release filenames. Existing fixed-future files remain in place so
the two studies cannot be confused during reproduction.

### 6.2 Reproduction boundary

The released standard-library analysis must recompute, from sanitized
observation-level data:

- the three useful-hit totals;
- the three Flood-minus-Cold task-step advantages;
- all six numeric causal rules;
- outside negative-transfer count;
- per-arm success, calls, task steps, and tokens;
- physical and full-charge compute totals;
- every number used by the primary figure and tables.

The artifact reproduces the reported analysis. It does not claim to reproduce
the provider calls or the private execution environment end to end.

### 6.3 Public-safety boundary

The release excludes:

- raw provider requests, responses, prompts, and request identifiers;
- credentials and environment files;
- private host paths, usernames, temporary roots, and infrastructure details;
- private Harness implementation source;
- unsealed C3 work or files from an active worktree.

An allowlist-based exporter is preferred over copying and then redacting the
private aggregate. Public-safety tests scan both content and filenames before
release.

## 7. Citation and writing integrity

- Every external claim receives a verified primary or authoritative citation.
- Related-work citations are checked for existence, claim support, and DOI when
  available.
- Paper-generated claims trace to released rows or evidence identities.
- The manuscript distinguishes evidence, interpretation, and future work.
- The prose receives a final anti-slop pass: no throat-clearing, inflated
  novelty, slogan-like claims, or repeated binary contrasts.
- The title, abstract, introduction, results, and conclusion repeat the same
  claim boundary.

## 8. Licensing and metadata

- Manuscript, prose documentation, protocol text, and public data use
  **CC BY 4.0**.
- Reproduction, validation, and figure-generation source code use the
  **MIT License**.
- A root license map states which paths receive each license.
- `CITATION.cff` and `.zenodo.json` carry the same title, author, version,
  release date, keywords, and repository URL. Zenodo's record-level license is
  CC BY 4.0; the root license map and source headers identify MIT-covered code.
- The first GitHub-triggered Zenodo record may mint its DOI after the release is
  archived. The repository records that DOI in a follow-up metadata commit and
  all later versions; it does not rewrite the archived release.

## 9. Validation and release gates

### 9.1 Manuscript gate

- The final arXiv-compatible layout contains 10--12 pages from Introduction
  through Limitations and Discussion, excluding references, statements, and
  appendix.
- LaTeX compiles from a clean source tree without shell escape.
- The arXiv source bundle compiles independently and contains no absolute path.
- All mandatory statements are present.
- No result appears without a released-data or evidence-ledger source.

### 9.2 Artifact gate

- Fresh reproduction commands exit zero and match locked results exactly.
- Unit tests, public-safety checks, secret scans, and SHA-256 validation exit
  zero.
- Generated figures match the released values.
- The release contains no active-worktree file or private evidence payload.

### 9.3 Review gate

- One methodology review and one devil's-advocate review examine the same PDF
  and artifact commit.
- Critical issues block publication.
- Revisions receive a final citation/data/claim integrity pass.
- The user confirms the final PDF, metadata, and public release action.

### 9.4 Completion-state boundary

- **Research-complete** means the manuscript, released analysis artifact, source
  bundle, and reviews pass Sections 9.1--9.3 at one exact commit.
- **Distribution-complete** means the verified GitHub release is public and its
  Zenodo record resolves to the same release.
- A Zenodo outage cannot revoke research-complete status or invalidate the
  scientific artifact. It leaves distribution incomplete and must be reported
  as an infrastructure state.

## 10. Release sequence

1. Work on `agent/flood-v2-preprint` in the independent public-artifact repo.
2. Build the public-safe shifted-overlap artifact.
3. Rewrite and compile the manuscript.
4. Run reproduction, public-safety, citation, manuscript, and source-bundle
   checks.
5. Read C3/C2W16 status once without changing or interrupting it; apply the
   appendix gate in Section 4.2.
6. Run methodology and adversarial review, then resolve blocking findings.
7. Push the branch and open a reviewable pull request.
8. After user confirmation, merge the verified commit, tag
   `v2.0.0-preprint`, and publish one GitHub release with locked assets.
9. Wait for Zenodo ingestion, record the DOI, and verify that the public record
   resolves to the intended release.

If Zenodo ingestion fails, the GitHub release remains the public timestamp. Fix
metadata on a new release version rather than deleting or silently replacing
the archived record.

## 11. Success criteria

The research artifact is research-complete when:

- the narrow paper and public artifact pass the manuscript, artifact, and review
  gates at one exact commit;
- the arXiv-ready source bundle compiles independently;
- the active Flood/C3 worktree remains untouched by paper work.

Distribution is complete when:

- the GitHub release is public and identifies its exact commit and assets;
- the Zenodo DOI resolves to that same release; and
- the final report distinguishes research-complete status, the GitHub public
  timestamp, Zenodo archival status, and any later arXiv moderation or
  acceptance state.
