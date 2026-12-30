"""Real archived GP/Q/Sprint UI + separately marked navigation/fault fixtures."""

import _bootstrap
import copy, json, time, statistics
from pathlib import Path
from datetime import datetime, timezone
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

ROOT = Path(__file__).resolve().parents[2]
FRONT = 'http://127.0.0.1:8090'
BACK = 'http://127.0.0.1:5000'


def main():
    options = webdriver.ChromeOptions()
    options.page_load_strategy = 'eager'
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1600,1250')
    options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    browser = webdriver.Chrome(options=options)
    wait = WebDriverWait(browser, 45)
    checks = []
    motion = []
    latencies = []
    outcomes = []

    def check(name, scope='VERIFIED_BROWSER'):
        checks.append({'check': name, 'status': scope})

    def dismiss():
        if browser.find_element(By.ID, 'race-transition').is_displayed():
            browser.find_element(By.ID, 'dismiss-transition').click()
            wait.until(lambda b: not b.find_element(By.ID, 'race-transition').is_displayed())

    def load(race, code, at):
        browser.get(f'{FRONT}/race-control/{race}?session={code}&mode=REPLAY&autostart=true&paused=true&at={at}')
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        dismiss()

    def select(number):
        Select(browser.find_element(By.ID, 'favorite-driver')).select_by_value(str(number))
        wait.until(lambda b: b.find_element(By.ID, 'driver-code').text == ('VER' if number == 3 else 'RUS'))

    def map_values():
        return browser.execute_script(
            "return [...document.querySelectorAll('.rc-car')].filter(e=>e.style.display!=='none').map(e=>({driver:Number(e.dataset.driver),xy:e.getAttribute('transform'),sample:Number(e.dataset.sampleAt),state:e.dataset.positionState}))"
        )

    def seek(offset):
        browser.execute_script(
            "const s=document.getElementById('seek');s.value=arguments[0];s.dispatchEvent(new Event('input'))", offset
        )
        time.sleep(0.4)

    try:
        # Future practice must remain disconnected while independent archive access works.
        browser.get(FRONT + '/race-control/212?session=FP1')
        wait.until(lambda b: 'Starts' in b.find_element(By.ID, 'availability-title').text)
        assert not browser.find_element(By.ID, 'connect').is_enabled()
        assert browser.find_element(By.ID, 'replay-open').is_displayed()
        assert not browser.find_element(By.CSS_SELECTOR, '.rc-outcome-table-wrap').is_displayed()
        check('future_mexico_fp_countdown_no_artificial_live_compact_not_a_race')
        browser.find_element(By.ID, 'replay-open').click()
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')) >= 2)
        assert all('verified archive' in a.text for a in browser.find_elements(By.CSS_SELECTOR, '.rc-replay-choice'))
        check('upcoming_to_verified_archives_without_waiting_for_future_session')
        browser.find_element(By.ID, 'replay-close').send_keys('\ue00c')
        assert not browser.find_element(By.ID, 'replay-dialog').is_displayed()
        check('replay_dialog_keyboard_escape')
        # US Qualifying and a delayed GP use genuine archived measured positions.
        for race, key, code in ((211, 11392, 'Q'), (209, 11731, 'R')):
            catalog = requests.get(f'{BACK}/race-control/{race}/catalog', timeout=25).json()
            session = next(s for s in catalog['sessions'] if s['session_key'] == key)
            # Fetch frame metadata once; model inputs are still strictly at each cursor.
            probe = requests.get(
                f'{BACK}/race-control/{race}/{key}/frame',
                params={
                    'mode': 'REPLAY',
                    'at': datetime.fromisoformat(session['date_start']).timestamp() + 700,
                    'driver': 3,
                },
                timeout=25,
            ).json()
            start = datetime.fromisoformat(probe['meta'].get('timeline_start', session['date_start'])).timestamp()
            at = start + 600
            load(race, code, at)
            select(3)
            wait.until(
                lambda b: b.find_element(By.ID, 'telemetry-note').get_attribute('data-sample-at') not in ('', None)
            )
            assert '104%' not in browser.find_element(By.ID, 'car-inputs').text
            assert float(browser.find_element(By.ID, 'telemetry-note').get_attribute('data-sample-at')) <= at + 0.1
            if code == 'Q':
                assert browser.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text == 'NOT_A_RACE'
                assert not browser.find_element(By.CSS_SELECTOR, '.rc-outcome-table-wrap').is_displayed()
                assert browser.find_elements(By.CSS_SELECTOR, '[data-session-target]')
                assert browser.find_element(By.ID, 'projection-status').text == 'NOT_A_RACE'
                assert (
                    browser.find_element(By.ID, 'outlook-context').text
                    and not browser.find_element(By.ID, 'outlook-note').text
                )
                check('qualifying_keeps_map_timing_sectors_telemetry_with_compact_race_guidance')
            first = map_values()
            assert len(first) > 15 and all(p['sample'] <= at + 0.1 for p in first)
            browser.find_element(By.ID, 'play-pause').click()
            time.sleep(2)
            browser.find_element(By.ID, 'play-pause').click()
            second = map_values()
            moved = [
                p['driver'] for p in second if any(a['driver'] == p['driver'] and a['xy'] != p['xy'] for a in first)
            ]
            measured = requests.get(
                f'{BACK}/race-control/{race}/{key}/frame', params={'mode': 'REPLAY', 'at': at, 'driver': 3}, timeout=25
            ).json()
            assert moved
            assert 'fresh' not in browser.find_element(By.ID, 'position-status').text
            motion.append(
                {
                    'race_id': race,
                    'session_key': key,
                    'at': at,
                    'visible_first': len(first),
                    'visible_second': len(second),
                    'moved_drivers': moved,
                    'before': first,
                    'after': second,
                    'source': measured.get('source')
                    or measured['meta'].get('historical_provider', 'OpenF1 historical'),
                    'selected_pit_state': measured['selected']['in_pit'],
                }
            )
            seek(630)
            wait.until(
                lambda b: float(b.find_element(By.ID, 'telemetry-note').get_attribute('data-sample-at') or 0)
                <= start + 630 + 0.1
            )
            seek(600)
            assert browser.find_element(By.ID, 'driver-code').text == 'VER'
            assert all(p['sample'] <= start + 600 + 0.2 for p in map_values())
            check('measured_positions_backward_seek_and_driver_preserved_' + code)
            for speed in ('2', '5'):
                Select(browser.find_element(By.ID, 'speed')).select_by_value(speed)
                before = browser.find_element(By.ID, 'elapsed').text
                browser.find_element(By.ID, 'play-pause').click()
                time.sleep(1.1)
                browser.find_element(By.ID, 'play-pause').click()
                assert browser.find_element(By.ID, 'elapsed').text != before
            paused = browser.find_element(By.ID, 'elapsed').text
            time.sleep(0.5)
            assert browser.find_element(By.ID, 'elapsed').text == paused
            check('pause_resume_x2_x5_' + code)
            select(63)
            wait.until(lambda b: b.find_element(By.ID, 'telemetry-note').get_attribute('data-driver') == '63')
            assert browser.find_element(By.ID, 'driver-code').text == 'RUS'
            check('driver_switch_removes_previous_telemetry_' + code)
            browser.execute_script('window.scrollTo(0,0)')
            browser.save_screenshot(str(ROOT / f'docs/screenshots/repair-{code.lower()}-desktop.png'))
        # Five GP cuts exercise engine -> Flask -> Spring -> UI, not a fixture output.
        start = motion[1]['at'] - 600
        end = datetime.fromisoformat('2026-10-04T10:20:15.170+00:00').timestamp()
        for fraction in (0.1, 0.25, 0.5, 0.75, 0.9):
            at = start + (end - start) * fraction
            for _ in range(30):
                began = time.perf_counter()
                r = requests.get(
                    f'{FRONT}/race-control/api/209/11731/frame',
                    params={'mode': 'REPLAY', 'at': at, 'driver': 3},
                    timeout=25,
                )
                r.raise_for_status()
                frame = r.json()
                latencies.append((time.perf_counter() - began) * 1000)
                p = frame['outcome_probabilities']
                if p['status'] != 'COMPUTING':
                    break
                time.sleep(0.2)
            assert p['status'] in ('ESTIMATE', 'PARTIAL_INPUTS') and len(p['predictions']) == 22
            assert all(
                0 <= v['win_probability'] <= v['podium_probability'] <= v['top10_probability'] <= 1
                for v in p['predictions']
            )
            outcomes.append(
                {
                    'fraction': fraction,
                    'cutoff': p['feature_cutoff_utc'],
                    'status': p['status'],
                    'predictions': p['predictions'],
                    'snapshot_id': p['snapshot_id'],
                }
            )
        check('five_real_gp_cutoffs_full_field_model_proxy_pipeline')
        load(209, 'R', start + 2500)
        wait.until(
            lambda b: b.find_element(By.CSS_SELECTOR, '[data-outcome-state]').text in ('ESTIMATE', 'PARTIAL_INPUTS')
        )
        assert len(browser.find_elements(By.CSS_SELECTOR, '[data-outcome-rows] tr')) == 22
        check('real_gp_probabilities_rendered')
        load(210, 'SPRINT', datetime.fromisoformat('2026-10-10T10:05:00+00:00').timestamp())
        wait.until(lambda b: 'Top 8' in b.find_element(By.CSS_SELECTOR, '[data-outcome-scoring]').text)
        check('real_sprint_top8_points_not_top10')
        for width in (320, 390, 768, 1440, 1920):
            browser.execute_cdp_cmd(
                'Emulation.setDeviceMetricsOverride',
                {'width': width, 'height': 1100, 'deviceScaleFactor': 1, 'mobile': width < 700},
            )
            assert browser.execute_script('return document.documentElement.scrollWidth<=innerWidth'), width
            browser.execute_script("document.getElementById('replay-open').click()")
            wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')) > 1)
            assert browser.execute_script(
                "const r=document.getElementById('replay-dialog').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth"
            )
            if width == 390:
                browser.save_screenshot(str(ROOT / 'docs/screenshots/repair-replay-mobile.png'))
            browser.find_element(By.ID, 'replay-close').click()
            check('responsive_replay_dialog_' + str(width))
        browser.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride', {})
        browser.get(FRONT + '/race-control/210?session=999999&autostart=true')
        wait.until(lambda b: 'Invalid session key' in b.find_element(By.ID, 'availability-title').text)
        assert not browser.find_element(By.ID, 'connect').is_enabled()
        check('invalid_session_never_silently_autostarts_another_feed')
        # Separate window and browser back/reload use actual stored archive links.
        load(211, 'Q', motion[0]['at'])
        browser.execute_script('window.scrollTo(0,0)')
        main = browser.current_window_handle
        browser.find_element(By.ID, 'popout').click()
        wait.until(lambda b: len(b.window_handles) == 2)
        child = next(h for h in browser.window_handles if h != main)
        browser.switch_to.window(child)
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        browser.find_element(By.ID, 'replay-open').click()
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')) > 1)
        link = next(
            a
            for a in browser.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')
            if '/race-control/210?' in a.get_attribute('href') and 'session=11388' in a.get_attribute('href')
        )
        link.click()
        wait.until(lambda b: '/210?' in b.current_url)
        assert 'standalone=true' in browser.current_url
        browser.refresh()
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        browser.back()
        wait.until(lambda b: '/211?' in b.current_url)
        check('separate_window_cross_weekend_replay_back_reload')
        browser.close()
        browser.switch_to.window(main)
        errors = [e for e in browser.get_log('browser') if e['level'] == 'SEVERE' and 'favicon' not in e['message']]
        assert not errors, errors
        report = {
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'checks': checks,
            'measured_motion': motion,
            'gp_outcomes': outcomes,
            'http_frame_ms_p50': statistics.median(latencies),
            'http_frame_ms_p95': max(latencies),
            'browser_errors': errors,
            'real_active_live_tested': False,
            'live_status': 'PENDING_LIVE_SESSION',
        }
        (ROOT / 'docs/verificari/race-control-repair-browser.json').write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps({k: v for k, v in report.items() if k not in ('gp_outcomes', 'measured_motion')}, indent=2))
    finally:
        browser.quit()


if __name__ == '__main__':
    main()
