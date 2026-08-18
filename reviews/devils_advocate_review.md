<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Flood v2 devil's-advocate review

## Frozen review target

- Git commit: `4f13dc6c1ff4c5c925c4dc624a58dd238cc3b097`
- Preprint PDF SHA-256:
  `6de0d689d02ea05ab6b73b544c0ccb122af7e958f395cd1763697b6f6bd7850a`
- Controlled-overlap report file SHA-256:
  `75fdadc910dce2318113f2c48e9aeb29e68638dcbb843df003abd26c6d8e0ce4`
- arXiv source bundle SHA-256:
  `042f5432328282b21b02ea5bb7e7bed5b5fc8dac2fd8373c1d96a10f150c21da`

## Strongest alternative explanation

The benchmark constructs how many revealed tasks are eligible to match the
pre-reveal inventory. The 48/24/0 hit sequence can therefore be explained as a
successful manipulation check, not as evidence that Flood anticipates an
unknown task distribution. The 103/53/0 task-step sequence can likewise arise
because compatible checkpoints mechanically contain completed task steps. The
experiment demonstrates a bounded execution-and-reuse mechanism inside its
fixture; it does not establish forecasting ability, better reasoning, or total
efficiency. The frozen manuscript now adopts exactly that narrower reading.

## Challenge tests

### D-01 — Hidden future access

- Challenge: Flood may have received task-specific information before reveal.
- Evidence: source evidence reports disjointness, replay, permission, and
  receipt-binding checks; outside-origin rows never select a receipt. The public
  package omits the environments and cannot independently rerun those checks.
- Disposition: accepted limitation. The paper treats them as cryptographically
  bound source assertions and does not claim open-world anticipation.

### D-02 — Tautological overlap construction

- Challenge: useful hits equal the designed count of eligible positions.
- Evidence: 16/8/0 eligible positions per seed become 48/24/0 useful hits.
- Disposition: resolved. `U(c)` is explicitly a manipulation-and-admission
  check. The performance-adjacent descriptive response is post-reveal task work,
  and even that is confined to the frozen fixture.

### D-03 — Denominator inflation and pseudo-replication

- Challenge: “48 records per condition” may sound like 48 independent trials.
- Evidence: records are nested in only three generator seeds; conditions within
  a seed share the same pre-reveal inventory.
- Disposition: resolved. The manuscript calls the rows structured observations,
  reports per-seed totals, and makes no population inference.

### D-04 — Selective baseline reporting

- Challenge: a deliberately broad OnDemand search is weak and could exaggerate
  Flood's appearance; no strong planner or adaptive allocator is implemented.
- Evidence: every arm-condition outcome is shown. Cold, not OnDemand, defines
  the headline step estimator. The limitations name omitted strong baselines.
- Disposition: accepted limitation. No algorithmic-superiority claim remains.

### D-05 — Compute concealment

- Challenge: reporting only post-reveal work can hide the speculative sweep.
- Evidence: the paper reports physical and full-charge study totals, arm-level
  physical totals, and per-condition full-charge Flood totals. Flood uses far
  more total compute than Cold.
- Disposition: resolved. The paper states verbatim that Flood does not
  demonstrate a total-compute advantage.

### D-06 — Zero-overlap safety overclaim

- Challenge: equal success and task steps at zero overlap could be sold as “no
  downside.”
- Evidence: `N` covers only Cold-success/Flood-failure outside pairs; the shared
  pre-reveal sweep remains charged.
- Disposition: resolved. Mechanism boundary, fallback outcome, and cost are
  reported as separate observations.

### D-07 — Synthetic-family overreach

- Challenge: exact results may be presented as a law or general scaling trend.
- Evidence: only three controlled overlap points and three fixed seeds exist.
- Disposition: resolved. Prominent surfaces use “sealed descriptive pattern in
  one frozen synthetic family”; forbidden generalizing phrases are absent.

### D-08 — Artifact leakage or selective sanitization

- Challenge: public files may leak credentials, host paths, identifiers, or
  private provider payloads, while sanitization may remove rows that hurt the
  result.
- Evidence: the public scanner checks release text and archive members; the CSV
  has exactly 144 rows and a fixed schema; the reproducer rejects duplicate,
  missing, reordered, or origin-invalid matrices. Four ordinary rejections stay
  in the summaries.
- Disposition: resolved for the released package. Sanitization still prevents
  independent inspection of private receipt content, which remains an accepted
  limitation.

### D-09 — Dependence on unreported private execution

- Challenge: readers can reproduce arithmetic but not the provider execution
  that generated the rows.
- Evidence: the release deliberately excludes raw provider traffic, prompts,
  environments, receipt payloads, and private Harness source.
- Disposition: accepted limitation. The artifact claims analysis reproduction
  only.

### D-10 — Post-hoc rule construction

- Challenge: monotonic rules may have been written after the numeric sequence
  was known.
- Evidence: the source aggregate binds an internal manifest digest, but the
  public projection has no independent pre-execution timestamp.
- Disposition: accepted audit limit with corrected wording. The paper identifies
  the exact frozen rules and calls 48/24/0 and 103/53/0 observations, while no
  longer suggesting that the public package independently proves chronology.

## Verdict

The strongest skeptical reading and the manuscript's final claim now coincide:
this is a controlled demonstration that verified compatible work can be moved
across reveal inside one frozen synthetic family. No critical blocker remains,
provided the paper is not presented as forecasting, general effectiveness,
population inference, or total-compute superiority.
