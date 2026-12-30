# Race Control probability board

The new panel is in the existing Race Control template immediately after Weekend Session and before track map. It uses the existing motorsport palette, typography, page container and responsive rules. The full roster is in one bounded scrollable table, not a separate page.

Desktop columns: current position, team stripe, code, full name/team, Win, Podium, classified Top10, Points, conditional expected position and Win change in percentage points. Discrete bars accompany numeric values; missing values use an em dash, never 0%. Hovering a probability exposes Monte Carlo sampling SE with an explicit distinction from model error.

Sorting supports the four markets or current position. A Whole field / Selected driver filter preserves the underlying roster. Selecting a driver invokes existing `pick(number)`, updating favorite selection, details, sectors, map highlight and associated charts on the normal frame request. The identity is a keyboard-operable button with a visible focus ring; null identities remain visible and disabled.

On 320/390px phones, identity, Win and Points remain compact. “More metrics” exposes remaining columns inside the table's horizontal scroll area. The page itself does not overflow. All drivers remain accessible through the table's own vertical scroll. Viewports 320/390/768/1440/1920 are checked in real Chrome. Reduced-motion preference is respected by the existing page rules; probability updates do not use flashing effects.

Status labels separate HISTORICAL REPLAY, LIVE · ESTIMATE, STALE, unavailable/computing and VERIFIED RESULT. Feature cutoff, generation UTC, model version, draw count and NOT_VALIDATED are visible. Scoring explicitly labels classified Top8 for modern Sprint, Top3 for 2021 Sprint, Top10 for normal GP, or published awards for a final result. The panel retains the required experimental disclosure.

Replay follows the same simulation clock as the existing map. Pause does not advance time; COMPUTING can continue polling until its result arrives. Seek and session change immediately clear old probabilities, then load/cache the reconstructed requested state. The existing request generation guard discards stale responses. A cache result built at a later cutoff cannot be reused backward unless normalized feature content has independently been rebuilt and is identical at the earlier cutoff.

Trends compare only consecutive valid estimates with the same session, mode, model and configuration, increasing cutoff and changed input fingerprint. They reset on seek/session change and do not compare live with replay. Stale/backend errors keep visible last-known values only where safe and label them; no false live animation is generated.

Separate-window and fullscreen controls remain the existing ones. Multiple windows share the backend worker/cache while keeping their own play/seek state. Evidence: [browser report](../../evaluare/rapoarte-initiale/live-outcome-browser.json), [desktop](../../screenshots/live-outcomes-desktop.png), [mobile](../../screenshots/live-outcomes-mobile.png).
# October 26 repair

NOT_A_RACE is now a compact explanation with Race/Sprint shortcuts; FP/Q map/timing/telemetry remain usable. Initial future race context uses WAITING_FOR_START and request failures use ERROR. The masthead REPLAY chooser works independently of outcome eligibility. Paused viewers poll for both background outcomes and telemetry. Full-field real GP cuts and Sprint Top8 points are verified; see [repair evidence](../../istoric/reparatii-estimare.md) and [A–H report](../../istoric/reparatii-raport.md). EXPERIMENTAL is supported as an estimate renderer status without hiding the underlying PARTIAL_INPUTS quality state.

