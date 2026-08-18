<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Flood v2 methodology review

## Frozen review target

- Git commit: `4f13dc6c1ff4c5c925c4dc624a58dd238cc3b097`
- Preprint PDF SHA-256:
  `6de0d689d02ea05ab6b73b544c0ccb122af7e958f395cd1763697b6f6bd7850a`
- Controlled-overlap report file SHA-256:
  `75fdadc910dce2318113f2c48e9aeb29e68638dcbb843df003abd26c6d8e0ce4`
- arXiv source bundle SHA-256:
  `042f5432328282b21b02ea5bb7e7bed5b5fc8dac2fd8373c1d96a10f150c21da`

The review distinguishes a critical blocker, a major interpretation risk, an
important clarity or auditability issue, and a minor presentation issue. The
target includes corrections found during review of its parent snapshots.

## Findings

### M-01 — Public chronology does not independently prove preregistration timing

- Severity: major
- Location: Experimental Design, Frozen question and evidence identity;
  Limitations and Discussion, Verification and release limits; public protocol
- Evidence: the public preregistration projection contains the bound source
  digest and frozen rules but no external pre-execution timestamp. The private
  source manifest and provider transcript are intentionally unreleased.
- Required correction: identify the manifest as an internal pre-execution
  manifest, state what it froze, and say that the public package cannot
  independently establish the chronology from an external timestamp.
- Disposition: resolved. The manuscript and protocol now make all three points.

### M-02 — Useful-hit totals can be mistaken for an independent performance endpoint

- Severity: major
- Location: Experimental Design, Estimands; Results, Overlap and useful reuse
- Evidence: the intervention constructs 16, 8, and 0 inside-origin positions per
  seed, while a useful hit requires an admitted compatible receipt. The observed
  48/24/0 totals exactly follow those eligible counts.
- Required correction: label `U(c)` as a manipulation-and-admission check and
  prevent 48/24/0 alone from carrying an effectiveness claim.
- Disposition: resolved. The paper now states this before interpreting the
  measured post-reveal task-step response `A(c)`.

### M-03 — Row count can invite pseudo-replication

- Severity: major
- Location: Experimental Design, Synthetic task family and overlap intervention
- Evidence: 144 rows are nested within three frozen generator seeds, and the
  three conditions within a seed reuse the same pre-reveal inventory.
- Required correction: state that the rows are structured within-seed
  observations rather than 144 independent replications, and that the Latin
  square balances order labels without estimating an order effect.
- Disposition: resolved. No confidence interval, significance test, or
  population-level claim is reported.

### M-04 — Study-wide compute totals obscure the arm-level cost contrast

- Severity: major
- Location: Results, Compute accounting
- Evidence: the study totals combine Flood, Cold, and OnDemand. The released
  seed summaries permit direct arm totals and per-condition full charging.
- Required correction: report Flood, Cold, and OnDemand physical totals, plus
  Flood and Cold per-condition full-charge totals.
- Disposition: resolved. Flood is now reported as 3,204 calls and 3,346,618
  accounted tokens under physical accounting, compared with Cold at 144 and
  117,397 and OnDemand at 9,216 and 9,760,511. The paper retains the explicit
  statement that Flood does not demonstrate a total-compute advantage.

### M-05 — The three arms need distinct causal roles

- Severity: important
- Location: Experimental Design, Arms and causal roles
- Evidence: the headline estimator subtracts Flood from Cold, whereas OnDemand
  is excluded from it.
- Required correction: define Flood versus Cold as remaining targeted work,
  Flood versus OnDemand as timing of broad execution, and OnDemand versus Cold
  as descriptive broad-search cost.
- Disposition: resolved in the frozen target. All arm-condition outcomes remain
  visible, and the paper says OnDemand is not a strong planner proxy.

### M-06 — Zero-overlap mechanism and downside claims must remain separate

- Severity: important
- Location: Estimands; Reliability and Negative Results; Discussion
- Evidence: `N=0` counts only outside records where Cold succeeds and Flood
  fails. It does not count excess compute, latency, or quality changes among
  successful outputs.
- Required correction: interpret zero hits and zero step advantage as the
  mechanism boundary, while treating zero observed `N` as one narrow fallback
  diagnostic.
- Disposition: resolved. The pre-reveal compute cost is reported separately.

### M-07 — Failure and missing-data handling must not silently improve totals

- Severity: important
- Location: Experimental Design, Inclusion, rejection, and integrity rules;
  Reliability and Negative Results
- Evidence: all evidence-valid rows, including failures, enter the sums. Four
  ordinary model-output rejections remain charged. Integrity uncertainty aborts
  rather than imputes, replaces, borrows, retries, or resumes.
- Required correction: retain these rules and list the observed rejections.
- Disposition: resolved in the frozen target. No outlier path is present.

### M-08 — Public reproduction is analysis-only

- Severity: important
- Location: Limitations and Discussion; Appendix C; README
- Evidence: the public package contains sanitized rows and cryptographic
  identities, but not raw receipts, generated environments, provider traffic,
  or private Harness code.
- Required correction: distinguish analysis reproduction from provider-call
  reproduction and identify replay/disjointness as bound source assertions.
- Disposition: accepted limitation and stated on every relevant surface.

### M-09 — C3 does not meet the appendix inclusion gate

- Severity: important
- Location: proposed evidence scope
- Evidence: the read-only checkpoint at commit
  `4b15454651c0d94743e5110f7505a046d121eec3` is a width-16 C2 live-identity
  checkpoint. It explicitly records no credential read, provider or Docker
  call, or live execution. It is neither a sealed C3 result nor a comparable
  100/50/0 overlap analysis.
- Required correction: exclude it from this manuscript without delaying the
  controlled-overlap paper.
- Disposition: excluded by design gate. The C3 checkout was not pulled, run,
  modified, interrupted, or contacted during this check.

### M-10 — Primary results table floated ahead of the Results heading

- Severity: minor
- Location: compiled PDF, boundary between Experimental Design and Results
- Evidence: default top-float placement allowed the primary table to appear
  above the final design requirements on page 6.
- Required correction: prevent a float from appearing before its source
  position while retaining the existing table order.
- Disposition: resolved by loading the standard `flafter` package.

## Verdict

No critical or major finding remains unresolved. The remaining limitations are
the intended scientific boundary: one synthetic family, three frozen seeds, no
strong adaptive baseline, no public end-to-end provider rerun, no external
preregistration timestamp, and no total-compute advantage.
