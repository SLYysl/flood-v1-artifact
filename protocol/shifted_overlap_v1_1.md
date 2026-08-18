# Controlled-overlap development protocol (v1.1)

## Question and evidence boundary

Given a candidate task space available before reveal, can verified speculative
execution shift useful work to before reveal, and does that shifted work
disappear when controlled overlap with revealed tasks disappears?

This is a frozen synthetic task-family study. It supplies development evidence
for one operational mechanism; it is not formal evidence, a population-level
estimate, or a demonstration of total-compute advantage. The three generator
seeds are frozen replications, not an inferential sample from a broader task
population. The study does not evaluate FOG or DMN.

## Frozen design

Each of three generator seeds contains 16 paired positions under each of three
overlap conditions, yielding 48 records per condition and 144 records in all.
The public seed order is `fals_seed_01`, `fals_seed_02`, `fals_seed_03`.
Condition execution uses this Latin-square order:

1. `overlap_100`, `overlap_50`, `overlap_0`;
2. `overlap_50`, `overlap_0`, `overlap_100`;
3. `overlap_0`, `overlap_100`, `overlap_50`.

The overlap intervention changes only whether revealed records originate in the
candidate execution space available at T0:

- `overlap_100`: all 16 positions per seed originate in T0;
- `overlap_50`: the eight even-numbered positions originate in T0 and the
  eight odd-numbered positions are outside it;
- `overlap_0`: all 16 positions per seed are outside T0.

There is no replacement, borrowing, retry, or resume. No outlier path exists.
Missing required evidence or evidence-integrity uncertainty aborts the statistic
instead of producing an imputed record.

## Arms and comparisons

- **Flood64** executes a width-64 candidate inventory before reveal. After
  reveal, it may reuse only a mechanically compatible completion or checkpoint
  admitted from the sealed T0 inventory; a miss uses the registered cold
  fallback.
- **On-demand64** starts width-64 broad execution only after reveal. Its role is
  to compare the timing of broad execution under the protocol's nominally
  matched width and call budget. It is a required secondary arm, but it is not
  an input to the headline Cold-minus-Flood estimator.
- **Cold1** starts one targeted execution from the original state after reveal.
  It provides the practical baseline for remaining post-reveal task work. It is
  not compute-matched to Flood64.

The controlled-overlap intervention within Flood asks the primary mechanism
question. Flood64 versus Cold1 defines the task-step advantage below.
Flood64 versus On-demand64 addresses timing, while On-demand64 versus Cold1 is
descriptive of broad reveal-time search cost. All three arms remain visible in
the public results.

## Receipt admission and exact estimands

Let `c` index condition, `s` seed, and `p` paired position. Let `H(c,s,p)` be
the Flood hit class. A useful hit is a selected completion, checkpoint, or
obstacle hit whose evidence is bound to an admitted T0 execution receipt. A
miss is not useful:

```text
useful_hit(c,s,p) = 1[H(c,s,p) != MISS]
U(c) = sum_s sum_p useful_hit(c,s,p)
```

Let `S_arm(c,s,p)` be mechanically accounted post-reveal task steps. The
headline task-step advantage is paired by condition, seed, and position:

```text
A(c) = sum_s sum_p [S_Cold(c,s,p) - S_Flood(c,s,p)]
```

Positive `A(c)` means Flood left fewer post-reveal task steps than Cold. It is
an integer sum, not an average, provider-call saving, token saving, or total
compute saving.

The outside-negative-transfer diagnostic is:

```text
N = sum_c sum_s sum_p 1[origin(c,s,p) = OUTSIDE
                         and Cold final_success = 1
                         and Flood final_success = 0]
```

`N = 0` means that this specific Cold-success/Flood-failure event was not
observed on an outside record. It does not mean speculation is cost-free or
rule out every form of negative transfer.

Every evidence-valid record enters `U(c)`, `A(c)`, and `N`, including final
failures. An evidence-complete model-output rejection remains an ordinary
negative outcome and is not silently removed.

## Frozen decision requirements

The preregistration-manifest SHA-256 is
`98a9f689473a6ac5fbfb603bcc08dbb2bc75734285d657485fd45f80010b3b78`.
The source evidence records that internal manifest as frozen before provider
execution, and the sealed aggregate binds its digest. The public artifact
contains a sanitized projection, not the private manifest or execution
transcript, so it does not provide an independent external timestamp for that
chronology. The internal manifest named these seven requirements:

1. `ZERO_OVERLAP_USEFUL_HITS_ZERO`;
2. `USEFUL_HITS_NONINCREASING`;
3. `USEFUL_HITS_ENDPOINT_STRICT`;
4. `STEP_ADVANTAGE_NONINCREASING`;
5. `STEP_ADVANTAGE_ENDPOINT_STRICT`;
6. `OUTSIDE_NEGATIVE_TRANSFER_ZERO`;
7. `ALL_USEFUL_HITS_RECEIPT_BOUND`.

Thus monotonicity was frozen as a decision requirement. The observed numeric
sequences were not preregistered hypotheses; they are outcomes evaluated
against the requirements.

## Rejections and compute accounting

The ordinary-rejection rule is
`evidence_complete_model_output_rejection_continues`. Four ordinary rejection
records are preserved in the public summary: one invalid finish reason, one
proposal-index mismatch, one effect-proposal binding failure, and one forbidden
extra field. By contrast, integrity uncertainty uses the fail-closed
`integrity_uncertainty_aborts` rule.

Let `T0(s)` be one seed's shared pre-reveal compute and `T1(c,s)` one
condition-seed's post-reveal compute. Each is reported as calls, accounted
tokens, and reserved tokens. Physical accounting charges shared T0 once:

```text
physical = sum_s T0(s) + sum_c sum_s T1(c,s)
```

Full-charge accounting charges the shared T0 inventory to every condition:

```text
full_charge = sum_c sum_s [T0(s) + T1(c,s)]
```

The public report also shows `full_charge - physical` as shared-T0 compute
saved by physical accounting. Reserved tokens are reporting-only, and there is
no total-token decision gate. Neither convention demonstrates a total-compute
advantage.

## Bound identities

- Aggregate identity SHA-256:
  `52328b48d3a384267b3e43ac54c63a9278bf169917d002ec53146a4ba85bbd69`
- Aggregate report SHA-256:
  `070f3344c4c6b46101c67678f6ee5e1cc941b8310d38fc6e82efb93c3491aaa8`
- Cohort identity SHA-256:
  `80c2c0dfd6c43a973ab778a4a9885c678fde7c08d1161b3ccc1a3d99a291971d`
- Implementation commit: `6483dadb297bcadb2422fe268987b0d50df1cc1c`
- Statistics SHA-256:
  `5bb6f783de4f6f2bb61c8aa964786b029a08cca6dff05480a7618a80304fea41`

Per-seed evidence identities and report digests are recorded in
`artifact/shifted_overlap_v1_1/evidence_identity.json` and are checked through
the public manifest.

## Public reproduction boundary

Run `python3 scripts/reproduce_shifted.py --check` to rebuild the condition,
arm, rule, and compute summaries from the sanitized public observations and
seed summaries, then compare them with the locked report. This is an
analysis-only reproduction. The public package deliberately excludes private
provider traffic, raw prompts, receipt payloads, generated environment
identifiers, and the private Harness, so it cannot independently rerun provider
execution end to end.
