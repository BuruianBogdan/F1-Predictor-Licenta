# Outcome features and temporal provenance

The feature builder consumes the same cutoff-filtered frame used by existing Race Control. Its bounded DTO is a model input, not new source timing or fabricated telemetry.

| Feature | Source / derivation | Missing handling / limitation |
|---|---|---|
| Identity, season, session kind, roster | Selected provider session plus read-only local RaceEntry | Unmapped entrants remain listed; unknown identity refuses joint probabilities |
| Current order, completed laps, lap deficit | Observed timing positions and laps ending by cutoff | Missing completed laps is critical; a one-lap crossing difference is allowed before inferring lapping |
| Gap to leader | Dated interval; else common completed-lap crossing; else observed field rank spacing | Crossing may be older; field imputation explicitly flagged and widens uncertainty; unresolvable gap refuses estimation |
| Pace and consistency | At most eight clean completed laps; last-five median and dispersion | Field median fallback labelled; insufficient field observations refuses estimation |
| Compound, age, used compounds | Current stint and completed historical lap/stint joins | Unknowns retained; field age or broad life scenario used, labelled partial |
| Degradation / life | Existing tyre estimator: stint trend or compound assumption, length and observed temperature | Estimates, not measured tread wear; fuel/traffic confounding remains |
| Pit loss and current stop | Earlier pit/lap observations; existing fallback and current flag multiplier | No future real pit events; original source uncertainty retained |
| Penalties | Dated explicit 5/10-second-style time-penalty messages identifying the car | Investigation/noted/possible is not a penalty; served clears accumulated pending penalties; drive-through/stop-go not quantified |
| Retirement, DNS, DSQ | Confirmed message/status or existing confirmed incident state | Stopped car alone does not prove permanent retirement |
| Flag | Dated Race Control messages | Explicit TRACK CLEAR ends SC/VSC; “IN THIS LAP” alone does not |
| Race distance | LIVE normalized observed LapCount or dated distance announcement; otherwise nominal distance / static circuit length | Nominal assumption labelled; actual final lap count is never borrowed from final results |
| Weather | Latest observed air/track temperature, rain, humidity and wind by cutoff | Missing stays null; only observed temperature/rain currently influence scenarios, no rain forecast |
| Hazard | Earlier verified GP car-lap exposure | No test-season fitting; insufficient data disables model |
| Pre-race prior | Saved non-replay prediction created before start with both training/feature cutoffs before start, correct race and session kind | Eligibility investigated; win-only priors are NOT mapped into an invented joint ranking |

Gap is quantized to 0.25 seconds and current pit elapsed time to two seconds to limit noise-only recomputation; these are modelling resolutions, not source precision. Original measured timing in the rest of the frame is untouched. Sector values, interval-to-ahead/behind, position changes, static circuit and weather metadata remain available to the rest of Race Control, but are not all separate predictors in v1. No GPS or car telemetry is used in outcome inference.

History rows require an observed completion timestamp at/before cutoff. When the historical frame has no explicit end, an already completed lap's observed duration plus its start determines the end. Future lap, control, pit and final-classification records are excluded. Current merged public keyframes are not replay history: replay never takes LapCount from that final merged state. A fingerprint omits raw histories, receipt time, selected driver and cursor, retaining only reconstructed current feature content and session provenance.

Retrospective provider archives can include later corrected times, revised stint boundaries and unavailable original publication times. Event-time filtering prevents look-ahead into future events; it cannot prove what an external live subscriber actually knew at each original wall-clock instant. Evaluation is explicitly archived event-time reconstruction, not a historically captured live trading backtest.
