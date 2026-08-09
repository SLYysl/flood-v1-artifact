# Fixed-future development protocol

## Question

Does executing a broad, deterministic candidate inventory before a hidden task
reveal reduce the work remaining afterward while preserving final success?

The protocol evaluates one finite Flood frontier cycle. It does not evaluate
the full always-on local service, a learned user-intent predictor, FOG, DMN, or
cross-task memory.

## Units and conditions

Three frozen generator seeds each instantiate 16 common structural positions.
The experiment therefore has 48 generated worlds per condition, while the
paired statistical units are the 16 positions.

- **Flood:** 64 logical workers execute candidate futures before reveal. After
  reveal, a sealed completion or checkpoint may be selected; a checkpoint can
  require at most one registered continuation call.
- **Cold:** one targeted worker starts from the original state after reveal.
- **OnDemand:** 64 targeted workers start from the original state after reveal.
  This matches Flood's logical width but places that work after reveal.

The Harness owns the logical population. “64 workers” does not mean 64 model
copies or 64 local processes; one or a few model backends may serve the worker
population through scheduling and isolation.

## Temporal boundary

At time T0, Flood alone runs its sealed candidate inventory. The controller
then reveals the hidden request and transition at T1. Cold and OnDemand begin
from the original state only after T1. Flood may use only evidence sealed at T0
and mechanically compatible with the revealed truth.

Pre-reveal mutation cannot be relabeled as post-reveal work, and post-reveal
mutation cannot be relabeled as pre-reveal work.

## Outcomes

- **Performance:** final hidden-check success.
- **Post-reveal efficiency:** calls, task steps, accounted tokens, failed
  probes, and descriptive time to first correct artifact.
- **Total compute:** all attributed calls, task steps, and accounted tokens,
  including Flood's pre-reveal work.
- **Reliability:** valid/failed terminals, proposal binding, hit class, miss,
  integrity abort, and ordinary worker failures.
- **Width ablation:** immutable prefixes of 8, 16, 32, and 64 workers.

## Exact paired test

For each structural position, the three seed-level baseline-minus-Flood task
step differences are summed. The analysis evaluates all 2^16 = 65,536 sign
assignments using integer arithmetic. Cold-minus-Flood and
OnDemand-minus-Flood are directional co-primary comparisons, each with frozen
alpha 0.025.

No seed or world is removed as an outlier. Missing required evidence is an
integrity abort rather than an imputed observation. Retry count is zero.

## Evidence boundary

The frozen umbrella terminal is
`DEVELOPMENT_FLOOD_EFFECT_REPLICATION_SUPPORTED`. It denotes development
support within this controlled family. The source evidence explicitly records
`formal_evidence=false` and `fog_integration=false`.

The sanitized artifact supports reanalysis of the reported outcomes. It does
not contain the private Harness, raw model/provider traffic, or the generated
environment fixtures needed for an independent end-to-end cloud rerun.
