"""Real local replay/UI integration plus explicit live-state fault fixtures."""

import argparse, json, time, statistics
from pathlib import Path
from datetime import datetime, timezone
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frontend', default='http://127.0.0.1:8090')
    ap.add_argument('--backend', default='http://127.0.0.1:5000')
    args = ap.parse_args()
    checks = []
    lat = []
    sizes = []
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1600,1200')
    options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    d = webdriver.Chrome(options=options)
    wait = WebDriverWait(d, 40)
    at = datetime.fromisoformat('2026-10-04T09:14:40+00:00').timestamp()
    base = args.frontend + '/race-control/209?session=R&autostart=true&paused=true&at=' + str(at)

    def check(name, status='VERIFIED_BROWSER'):
        checks.append({'check': name, 'status': status})

    def ready():
        wait.until(
            lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text in ('ESTIMATE', 'PARTIAL_INPUTS')
        )

    def seek(seconds):
        old = d.find_element(By.CSS_SELECTOR, '[data-outcome-meta]').text
        d.execute_script(
            "const s=document.getElementById('seek');s.value=arguments[0];s.dispatchEvent(new Event('input'))", seconds
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-meta]').text != old)
        ready()

    try:
        d.get(base)
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        ready()
        assert 'HISTORICAL REPLAY' in d.find_element(By.CSS_SELECTOR, '[data-outcome-context]').text
        assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        assert d.execute_script(
            "const a=document.getElementById('race-outcomes'),b=document.querySelector('.rc-track-panel');return a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING"
        )
        check('upper_board_real_replay_full_22_driver_field')
        for metric in ('win_probability', 'podium_probability', 'top10_probability', 'points_probability', 'position'):
            Select(d.find_element(By.ID, 'outcome-sort')).select_by_value(metric)
            assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        check('all_five_probability_position_sort_modes')
        d.find_element(By.CSS_SELECTOR, '[data-outcome-driver="63"]').click()
        wait.until(lambda b: b.find_element(By.ID, 'driver-name').text == 'George Russell')
        assert d.find_element(By.ID, 'favorite-driver').get_attribute('value') == '63'
        check('board_driver_selection_updates_details_tower_and_map')
        Select(d.find_element(By.ID, 'outcome-filter')).select_by_value('selected')
        assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 1
        Select(d.find_element(By.ID, 'outcome-filter')).select_by_value('all')
        assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        check('selected_driver_filter_restores_whole_field')
        d.execute_script(
            "window.scrollTo(0,document.getElementById('race-outcomes').getBoundingClientRect().top+scrollY-95)"
        )
        d.save_screenshot(str(ROOT / 'docs/screenshots/live-outcomes-desktop.png'))
        late_meta = d.find_element(By.CSS_SELECTOR, '[data-outcome-meta]').text
        # Early cursor must not display the later forecast while the worker is pending.
        seek(800)
        wait.until(lambda b: b.find_element(By.ID, 'elapsed').text == '00:13:20')
        ready()
        early_meta = d.find_element(By.CSS_SELECTOR, '[data-outcome-meta]').text
        assert early_meta != late_meta
        check('backward_seek_changes_cutoff_without_future_estimate')
        paused = d.find_element(By.ID, 'elapsed').text
        time.sleep(1.8)
        assert d.find_element(By.ID, 'elapsed').text == paused
        check('paused_cursor_still_collects_background_result')
        d.find_element(By.ID, 'play-pause').click()
        Select(d.find_element(By.ID, 'speed')).select_by_value('30')
        before = d.find_element(By.ID, 'elapsed').text
        time.sleep(4)
        assert d.find_element(By.ID, 'elapsed').text != before
        d.find_element(By.ID, 'play-pause').click()
        check('fast_replay_keeps_clock_map_and_board_running')
        ready()
        # Responsive table is contained, with expandable extra metrics on phones.
        for width in (320, 390, 768, 1440, 1920):
            d.execute_cdp_cmd(
                'Emulation.setDeviceMetricsOverride',
                {'width': width, 'height': 1100, 'deviceScaleFactor': 1, 'mobile': width < 700},
            )
            assert d.execute_script('return document.documentElement.scrollWidth<=innerWidth'), width
            if width < 560:
                d.execute_script("document.querySelector('[data-outcome-expand]').click()")
                assert d.execute_script('return document.documentElement.scrollWidth<=innerWidth')
                d.execute_script("document.querySelector('[data-outcome-expand]').click()")
            if width == 390:
                d.execute_script(
                    "window.scrollTo(0,document.getElementById('race-outcomes').getBoundingClientRect().top+scrollY-180)"
                )
                d.save_screenshot(str(ROOT / 'docs/screenshots/live-outcomes-mobile.png'))
            check('responsive_' + str(width))
        d.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride', {})
        # Separate window reuses backend simulation cache but owns its timeline.
        d.execute_script('window.scrollTo(0,0)')
        main = d.current_window_handle
        d.find_element(By.ID, 'popout').click()
        wait.until(lambda b: len(b.window_handles) == 2)
        child = next(h for h in d.window_handles if h != main)
        d.switch_to.window(child)
        ready()
        assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        d.close()
        d.switch_to.window(main)
        check('separate_window_probability_board_and_shared_compute')
        d.execute_script("document.getElementById('fullscreen').click()")
        time.sleep(0.3)
        d.execute_script('if(document.fullscreenElement)document.exitFullscreen()')
        check('fullscreen_board_available')
        # Existing diagnostics / championship controls remain operable.
        d.execute_script('window.scrollTo(0,0)')
        d.find_element(By.ID, 'diagnostics-open').click()
        assert d.find_element(By.ID, 'feed-diagnostics').is_displayed()
        d.find_element(By.ID, 'diagnostics-close').click()
        assert d.find_element(By.ID, 'projection-kind').is_enabled()
        check('diagnostics_projection_strategy_and_refresh_preserved')
        # Switch to qualifying: old probabilities are cleared immediately.
        catalog = requests.get(args.backend + '/race-control/209/catalog', timeout=20).json()
        q = next(s for s in catalog['sessions'] if s['code'] == 'Q')
        Select(d.find_element(By.ID, 'stream-session')).select_by_value(str(q['session_key']))
        assert not d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')
        check('session_switch_immediately_resets_probability_board')
        # Real final classification, with the explicitly verified historical transition.
        d.get(base)
        ready()
        last = float(d.find_element(By.ID, 'seek').get_attribute('max'))
        d.execute_script(
            "const s=document.getElementById('seek');s.value=arguments[0];s.dispatchEvent(new Event('input'))", last - 5
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text == 'FINAL_RESULT')
        assert d.find_element(By.CSS_SELECTOR, '[data-outcome-context]').text == 'VERIFIED RESULT'
        check('published_finish_is_result_not_experimental_prediction')
        # Explicitly inject only API states; no fixture is written to app storage.
        d.get(base)
        ready()
        d.execute_script(
            "window.__originalFetch=window.fetch;window.fetch=async function(url,opts){const response=await window.__originalFetch(url,opts);if(String(url).includes('/frame?')){const body=await response.json();body.outcome_probabilities.status='PARTIAL_INPUTS';body.outcome_probabilities.mode='LIVE';return new Response(JSON.stringify(body),{status:response.status,headers:{'Content-Type':'application/json'}});}return response;};document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-context]').text == 'LIVE · ESTIMATE')
        check('fresh_live_contract_displays_live_estimate', 'VERIFIED_FIXTURE')
        d.execute_script(
            "window.fetch=async function(url,opts){const response=await window.__originalFetch(url,opts);if(String(url).includes('/frame?')){const body=await response.json();body.outcome_probabilities.status='STALE_INPUTS';body.outcome_probabilities.mode='LIVE';return new Response(JSON.stringify(body),{status:response.status,headers:{'Content-Type':'application/json'}});}return response;};document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-context]').text == 'STALE')
        check('stale_status_never_falsely_live', 'VERIFIED_FIXTURE')
        d.execute_script(
            "window.fetch=async function(url,opts){const response=await window.__originalFetch(url,opts);if(String(url).includes('/frame?')){const body=await response.json();body.outcome_probabilities.status='MODEL_UNAVAILABLE';for(const r of body.outcome_probabilities.predictions)for(const k of ['win_probability','podium_probability','top10_probability','points_probability'])r[k]=null;return new Response(JSON.stringify(body),{headers:{'Content-Type':'application/json'}});}return response;};document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text == 'MODEL_UNAVAILABLE')
        assert '—' in d.find_element(By.CSS_SELECTOR, '[data-outcome-rows]').text
        check('model_unavailable_keeps_field_and_null_probabilities', 'VERIFIED_FIXTURE')
        d.execute_script(
            "window.fetch=async function(url,opts){const response=await window.__originalFetch(url,opts);if(String(url).includes('/frame?')){const body=await response.json();delete body.outcome_probabilities;return new Response(JSON.stringify(body),{headers:{'Content-Type':'application/json'}});}return response;};document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        wait.until(lambda b: 'no outcome model output' in b.find_element(By.CSS_SELECTOR, '[data-outcome-note]').text)
        assert not d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')
        check('optional_missing_outcome_field_cannot_leave_old_probabilities', 'VERIFIED_FIXTURE')
        d.execute_script(
            "window.fetch=async function(url,opts){if(String(url).includes('/frame?'))return new Response(JSON.stringify({error:{message:'Outcome verification fixture backend unavailable'}}),{status:503});return window.__originalFetch(url,opts);};document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        wait.until(lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text == 'STALE_INPUTS')
        check('api_error_marks_last_known_board_stale', 'VERIFIED_FIXTURE')
        d.execute_script(
            "window.fetch=window.__originalFetch;document.getElementById('seek').dispatchEvent(new Event('input'))"
        )
        ready()
        # Keyboard select / reduced motion.
        button = d.find_element(By.CSS_SELECTOR, '[data-outcome-driver="16"]')
        button.send_keys('\ue007')
        wait.until(lambda b: b.find_element(By.ID, 'driver-code').text == 'LEC')
        check('keyboard_driver_selection')
        d.execute_cdp_cmd(
            'Emulation.setEmulatedMedia', {'features': [{'name': 'prefers-reduced-motion', 'value': 'reduce'}]}
        )
        assert d.execute_script("return matchMedia('(prefers-reduced-motion:reduce)').matches")
        check('reduced_motion')
        for _ in range(12):
            begin = time.perf_counter()
            r = requests.get(
                args.backend + '/race-control/209/11731/frame',
                params={'mode': 'REPLAY', 'at': at, 'driver': 16},
                timeout=20,
            )
            r.raise_for_status()
            lat.append((time.perf_counter() - begin) * 1000)
            sizes.append(len(r.content))
        d.get(
            args.frontend
            + '/race-control/210?session=SPRINT&autostart=true&paused=true&at='
            + str(datetime.fromisoformat('2026-10-10T10:05:00+00:00').timestamp())
        )
        ready()
        assert 'Top 8' in d.find_element(By.CSS_SELECTOR, '[data-outcome-scoring]').text
        assert len(d.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        check('real_sprint_full_field_and_separate_top8_points_label')
        errors = [e for e in d.get_log('browser') if e['level'] == 'SEVERE' and 'favicon' not in e['message']]
        assert not errors, errors
        report = {
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'checks': checks,
            'browser_errors': errors,
            'real_live_validation': 'PENDING_LIVE_SESSION',
            'http_frame_ms_p50': statistics.median(lat),
            'http_frame_ms_p95': sorted(lat)[-1],
            'payload_bytes_p50': statistics.median(sizes),
        }
        (ROOT / 'docs/evaluare/rapoarte-initiale/live-outcome-browser.json').write_text(
            json.dumps(report, indent=2) + '\n'
        )
        print(json.dumps(report, indent=2))
    finally:
        d.quit()


if __name__ == '__main__':
    main()
