# Live outcome architecture

This addition extends the existing Flask frame and Spring Race Control page. It creates no service, feed transport, periodic endpoint, database migration or replacement UI. The initial audit is [LIVE_OUTCOME_AUDIT](LIVE_OUTCOME_AUDIT.md).

```mermaid
flowchart LR
    S[Existing public live / archived providers] --> F[Existing cutoff-filtered Race Control frame]
    DB[(Read-only entries / earlier results / saved priors)] --> C[Context and empirical hazard]
    F --> B[LiveOutcomeFeatureBuilder]
    C --> B
    B --> Q[Shared bounded prediction worker]
    Q --> M[Joint Monte Carlo classification]
    M --> K[Session + content + version LRU]
    K --> A[Existing frame: outcome_probabilities]
    F --> A
    A --> U[Existing Race Control: upper probability board]
```

`live_outcome_features.py` constructs a bounded per-driver input object, strips private histories and fingerprints normalized content. The cursor and selected driver do not change the content hash by themselves. Inputs are rebuilt at every requested cutoff before reuse; identical filtered content can legitimately occur at multiple cursors.

`live_outcome_simulation.py` creates a joint ranking for every draw, then aggregates all four markets from those same draws. No sampled trajectories are sent to the browser. It receives a deep copy, never shared mutable feed objects.

`live_outcome_service.py` holds one controlled worker per Flask process, at most four pending jobs, a 64-entry LRU, eight last-known sessions, eight context entries and sixteen debounce records. Its own reentrant lock protects scheduling and cache mutation. Context and historical hazard reads run before the existing feed lock. Monte Carlo runs after that lock is released, outside the HTTP request. A content-identical concurrent request shares the pending job or result. One-second minimum scheduling interval limits rapidly changing snapshots.

Session key, meeting key and LIVE/REPLAY mode partition results; fingerprint, model version and configuration identify each entry. Late results can populate their own cache entry but cannot overwrite a newer last-known cutoff. No viewer can receive a future estimate on backward replay seek. Older estimates returned during COMPUTING carry their actual feature cutoff and an explanatory note; the requested cutoff is separate. Stale live estimates retain their older cutoff and receive STALE_INPUTS.

The frontend retains existing request generation/sequence rejection, aborts and 20-second request timeout. Changing session or seeking clears the board immediately; paused replay continues the existing frame poll only while a worker result is COMPUTING. Normal polling remains approximately 1.3 seconds and requests only the existing frame.

The pool is process-local, not distributed. Multiple browser windows served by the same Flask process share work; multiple application processes would each compute separately. Queued old snapshots are bounded and ignored by the active viewer when superseded; they are not cancelled globally because another viewer may still need them.

Existing map, tower, strategy, wear, incidents, telemetry, projections and winner transitions remain attached to the frame. A shared flag parsing correction lets an explicit track-wide GREEN/CLEAR end SC/VSC; “IN THIS LAP” and “ENDING” alone do not imply that neutralisation already ended. This fixes an observed historical Sprint coverage defect without changing the old strategy simulation equations.

See [model](LIVE_OUTCOME_MODEL.md), [API](LIVE_OUTCOME_API.md), [UI](LIVE_OUTCOME_UI.md) and [limitations](LIVE_OUTCOME_LIMITATIONS.md).
