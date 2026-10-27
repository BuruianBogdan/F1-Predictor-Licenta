# Joint race outcome model v1

`race-outcome-v1` is an experimental generative finish simulation, not calibrated betting odds. It runs 1,800 seeded draws by default. Monte Carlo is useful here because a single simulated ordering supplies coherent Win, Podium, classified Top10 and Points events, including pit strategy and retirement uncertainty. Position alone cannot represent a trailing car with fresher tyres or an outstanding mandatory stop. The position baseline nevertheless remains stronger at winner Top-1 on the present matched test set; no superiority is claimed.

## Inputs and pace

All participants stay represented, including unknown identities. Missing active-car identity, completed laps, unresolvable gap or insufficient observed pace produces null markets for the entire field. The engine requires observed pace for at least 30% of active drivers, with a minimum of two where two are running. A sole remaining runner can use its own observed pace.

Recent clean pace is the median of the last five eligible laps from a maximum eight-lap history. The existing lap cleaner excludes pit, deleted, neutralised and markedly slow laps. Its flag history now correctly clears neutralisation on explicit track-wide CLEAR/GREEN. Relative pace is shrunk toward field median using `0.35 * clean_count / (clean_count + 5)`; these are declared heuristic constants, not test-fitted coefficients. Lap consistency sets uncertainty with a 0.2-second floor and a labelled 2-second fallback. Field pace/gap imputations widen uncertainty. No driver is deleted to improve coverage.

Each draw samples persistent pace variation and tyre-life variation (lognormal sigma 0.15). Future cumulative time starts with observed gap, explicit pending time penalties and any outstanding immediate pit loss. The existing wear/degradation estimator supplies empirical stint slope when possible and a compound assumption otherwise. A projected stop occurs near 82% of uncertain tyre life if more than three laps remain. A dry GP without observed use of two dry compounds includes a required change; Sprint has no such assumption. Fuel, traffic and compound offsets remain confounded, so the tyre scenario is a heuristic, not an optimized strategy.

Current SC/VSC reduces only immediate pit loss through existing multipliers; future flags, race interruptions, accidents and weather are not forecast. Observed rain broadens pace variation by a declared factor, not a fitted weather model. A red-flag suspension with unknown restart returns a provisional status. No future actual stint, stop or penalty is read as a feature.

## Retirement and classification

The baseline fits a constant per-car-lap hazard `failures / completed car-lap exposure` from verified GP seasons 2019–2023, restricted further to years strictly earlier than the target. The checked data has 378 failures, 113,344 completed car-laps and 2,072 eligible starters across 104 races: rate approximately 0.003335 per lap. DNS, DSQ and non-starters are excluded. At least ten races and 1,000 car-laps are required; without eligible data the model is unavailable. This is a pooled empirical exposure estimate transferred per lap to Sprint, not a driver-, season- or weather-conditioned survival model. Incident correlations are unmodelled.

A geometric draw supplies each running car's possible future retirement lap. Confirmed past DNF has a fixed observed completed distance; DNS/DSQ cannot occupy a classified slot. Running cars are ordered by simulated distance and elapsed time; cars at least floor(90% of the winner's laps) may be classified even after DNF. Equal simulated timing uses a stable identity tie-break, not duplicate ranks. Expected finish position is **conditional on being classified**; finish and classification probabilities are separate.

Every valid draw has at most one classified winner. All-retired/no-valid-running-winner scenarios remain explicit non-classified mass rather than forcing the Win sum to one. This treatment is a conservative simplification for extremely rare stopped/all-retired outcomes, not a complete adjudication of every FIA suspension rule. A confirmed earlier retirement cannot acquire a future Win probability. If observed distance is complete but no published classification is verified, no extra fictitious lap is simulated.

## Markets and scoring

For classified simulated position K, Win is P(K=1), Podium P(K≤3), Top10 P(K≤10), and Points the frequency of an actual positive award under the supported full-distance table. Non-classified mass is stored separately in each driver's distribution. GP tables cover 2019–2026; Sprint 2021 awards Top3 (3/2/1), Sprint 2022–2026 Top8 (8…1). Unsupported seasons have null points. Win ≤ Podium ≤ Top10 by construction. Full field sums cannot award more than one win, three podium places or ten Top10 places per draw.

The model assumes a normal full-distance finish. It does not price shortened races, insufficient green-flag running, dead heats or possible later disqualifications. The existing championship STOPPED_NOW calculation remains separate and is not overridden. GP expected points are withheld in 2019–2024 because the future fastest-lap bonus winner is not simulated. No fastest-lap bonus is awarded after 2024. Published results replace forecasts only after existing winner verification and complete identity mapping; the UI labels these as results. Historical latest classifications explicitly do not establish publication at the replay cutoff.

## Reproducibility and uncertainty

`LIVE_OUTCOME_SIMULATIONS` accepts 500–10,000 (default 1,800), and `LIVE_OUTCOME_SEED` an unsigned 64-bit seed (default 42). Invalid environment values disable only outcomes. Configuration hashing, input SHA256, model version, event cutoff and generation UTC accompany every output. Identical snapshots use identical random draws; no random seed per request.

Reported Monte Carlo sampling SE is sqrt(p(1−p)/draws), not a confidence interval for model accuracy. Calibration means agreement between predicted probabilities and empirical frequencies; simulation count alone cannot establish it. No calibrator was fitted: correlated observations from eleven races do not support a strong independent calibration claim. Independent per-market calibration could also violate the shared distribution constraints.

See [evaluation](LIVE_OUTCOME_EVALUATION.md). Primary rules: [FIA 2026 general provisions A2.2](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_a_general_provisions_-_iss_03_-_2026-06-25.pdf) and [sporting provisions B2.3/B2.5](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_b_sporting_-_iss_09_-_2026-10-01.pdf). Scoring methodology: [Gneiting & Raftery, 2007](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf).
