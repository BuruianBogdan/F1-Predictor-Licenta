# Live outcome initial audit

Initial branch main, clean workspace, HEAD `53f611ec9f0817931eba713b22724fb8f8e5dd71`. Work branch `codex/live-outcome-probabilities`. No embedded checkout remains. No commits/push performed by this task.

Existing Python/Flask, Spring/Thymeleaf and Race Control are retained. Strategy v1 runs 1,800 deterministic Gaussian finish-cost draws, omits missing-gap cars, supplies only Win/expected position, and executes during frame construction. Its four-session benchmark was below the current-leader baseline; no superiority is assumed. Tyre costs extrapolate observed/assumed degradation and deterministic stops, while fuel, traffic and compound comparability are only partially represented.

Planned measured corrections in this working tree: full roster consistency, conservative field-based fallbacks, empirical earlier-season retirement exposure, one shared position distribution for all result markets, content fingerprints, bounded single-worker scheduling outside the feed lock, and a board between Weekend Session and map. Strategy v1 remains available unchanged for comparison and The race ahead.

No source GPS/telemetry, official result or random live update is synthesized. Training/evaluation remain retrospective archived event-time reconstructions with unknown original publication delays. Live access remains a separate PENDING_LIVE_SESSION acceptance item.
