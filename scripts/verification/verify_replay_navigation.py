"""Controlled LIVE/navigation UI states; never evidence of actual live reception."""

import _bootstrap
import copy, json, time
from datetime import datetime, timezone
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def main():
    front = 'http://127.0.0.1:8090'
    back = 'http://127.0.0.1:5000'
    checks = []
    catalog = requests.get(back + '/race-control/209/catalog', timeout=25).json()
    session = copy.deepcopy(next(s for s in catalog['sessions'] if s['code'] == 'R'))
    now = time.time()
    session.update(
        date_start=datetime.fromtimestamp(now - 120, timezone.utc).isoformat(),
        date_end=datetime.fromtimestamp(now + 3600, timezone.utc).isoformat(),
        archive_at=datetime.fromtimestamp(now + 5400, timezone.utc).isoformat(),
        live_allowed=True,
        replay_allowed=False,
        state='LIVE_WINDOW',
    )
    catalog['sessions'] = [session]
    at = datetime.fromisoformat('2026-10-04T09:14:40+00:00').timestamp()
    frame = requests.get(
        back + '/race-control/209/11731/frame', params={'mode': 'REPLAY', 'at': at, 'driver': 3}, timeout=25
    ).json()
    frame.update(
        mode='LIVE',
        at=now,
        phase='RUNNING',
        winner=None,
        locations={},
        positions_available=False,
        connection={'status': 'STALE'},
        result_confirmation={'status': 'LIVE_LEADER'},
    )
    frame['outcome_probabilities'].update(mode='LIVE', status='STALE_INPUTS')
    archives = requests.get(back + '/race-control/210/replays', timeout=25).json()['sessions']
    archives = [r for r in archives if r['race_id'] == 210 and r['code'] == 'R']
    payload = {
        'catalog': catalog,
        'frame': frame,
        'sessions': archives,
        'return_live': {'race_id': 209, 'session_key': 11731},
    }
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1500,1100')
    options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    d = webdriver.Chrome(options=options)
    wait = WebDriverWait(d, 35)
    bridge = '''window.__nav=PAYLOAD;window.__nav.returnAllowed=true;window.__calls=[];const original=window.fetch;window.fetch=async function(url,opts){const u=String(url);window.__calls.push(u);if(u.includes('/race-control/api/209/catalog'))return new Response(JSON.stringify(window.__nav.catalog));if(u.includes('/race-control/api/209/11731/frame?'))return new Response(JSON.stringify(window.__nav.frame));if(u.includes('/race-control/api/209/11731/prepare'))return new Response(JSON.stringify({status:'SUCCESS'}));if(u.includes('/replays'))return new Response(JSON.stringify({sessions:window.__nav.sessions,return_live:window.__nav.returnAllowed?window.__nav.return_live:null}));return original(url,opts);};'''.replace(
        'PAYLOAD', json.dumps(payload)
    )
    d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': bridge})

    def check(name):
        checks.append(
            {'check': name, 'status': 'VERIFIED_INTEGRATION', 'evidence': 'controlled browser navigation fixture'}
        )

    try:
        d.get(front + '/race-control/209?session=R&mode=LIVE&autostart=true')
        wait.until(lambda b: b.find_element(By.ID, 'connection-badge').text == 'STALE')
        if d.find_element(By.ID, 'race-transition').is_displayed():
            d.find_element(By.ID, 'dismiss-transition').click()
            wait.until(lambda b: not b.find_element(By.ID, 'race-transition').is_displayed())
        assert d.find_element(By.ID, 'replay-open').is_displayed()
        assert d.find_element(By.CSS_SELECTOR, '[data-outcome-context]').text == 'STALE'
        check('stale_live_retains_replay_action_without_new_forecast')
        d.find_element(By.ID, 'replay-open').click()
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')) == 1)
        check('one_verified_replay_choice')
        d.find_element(By.CSS_SELECTOR, '.rc-replay-choice').click()
        wait.until(lambda b: '/210?' in b.current_url)
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        wait.until(lambda b: b.find_element(By.ID, 'return-live').is_displayed())
        assert 'mode=REPLAY' in d.current_url
        assert 'HISTORICAL REPLAY' in d.find_element(By.ID, 'connection-badge').text
        check('live_to_other_race_replay_has_independent_timeline_and_return_context')
        if d.find_element(By.ID, 'race-transition').is_displayed():
            d.find_element(By.ID, 'dismiss-transition').click()
            wait.until(lambda b: not b.find_element(By.ID, 'race-transition').is_displayed())
        d.execute_script('window.scrollTo(0,0)')
        d.find_element(By.ID, 'return-live').click()
        wait.until(lambda b: 'mode=LIVE' in b.current_url and '/209?' in b.current_url)
        wait.until(
            lambda b: any('mode=LIVE' in u and '/frame?' in u for u in b.execute_script('return window.__calls'))
        )
        check('return_to_revalidated_original_live_identity_uses_live_prepare_not_replay')
        if d.find_element(By.ID, 'race-transition').is_displayed():
            d.find_element(By.ID, 'dismiss-transition').click()
            wait.until(lambda b: not b.find_element(By.ID, 'race-transition').is_displayed())
        d.find_element(By.ID, 'replay-open').click()
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '.rc-replay-choice')) == 1)
        d.execute_script('window.__nav.sessions=[]')
        d.find_element(By.ID, 'replay-close').click()
        d.find_element(By.ID, 'replay-open').click()
        wait.until(lambda b: 'No verified' in b.find_element(By.ID, 'replay-status').text)
        assert d.find_element(By.CSS_SELECTOR, '#replay-dialog a[href="/races"]').is_displayed()
        check('no_archives_offers_calendar_without_fabrication')
        d.find_element(By.ID, 'replay-close').click()
        d.get(
            front
            + '/race-control/210?session=SPRINT&mode=REPLAY&autostart=true&paused=true&at=1791626700&return_race=209&return_session=11731'
        )
        wait.until(lambda b: b.find_element(By.ID, 'return-live').is_displayed())
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        if d.find_element(By.ID, 'race-transition').is_displayed():
            d.find_element(By.ID, 'dismiss-transition').click()
            wait.until(lambda b: not b.find_element(By.ID, 'race-transition').is_displayed())
        before = d.current_url
        d.execute_script('window.__nav.returnAllowed=false')
        d.find_element(By.ID, 'return-live').click()
        wait.until(lambda b: 'could not be confirmed' in b.find_element(By.ID, 'rc-notice').text)
        assert d.current_url == before
        assert not d.find_element(By.ID, 'return-live').is_displayed()
        check('expired_live_context_cannot_navigate_to_unavailable_session')
        d.refresh()
        wait.until(lambda b: b.find_element(By.ID, 'return-live').is_displayed())
        wait.until(lambda b: len(b.find_elements(By.CSS_SELECTOR, '#timing-rows tr')) == 22)
        d.execute_script(
            "const previous=window.fetch;window.fetch=(u,o)=>String(u).includes('/replays')?Promise.resolve(new Response(JSON.stringify({error:{message:'Explicit network failure fixture'}}),{status:503})):previous(u,o)"
        )
        before = d.current_url
        d.find_element(By.ID, 'return-live').click()
        wait.until(lambda b: 'could not be confirmed' in b.find_element(By.ID, 'rc-notice').text)
        assert d.current_url == before
        assert not d.find_element(By.ID, 'return-live').is_displayed()
        check('return_lookup_error_does_not_reuse_previously_valid_live_context')
        errors = [e for e in d.get_log('browser') if e['level'] == 'SEVERE' and 'favicon' not in e['message']]
        assert not errors, errors
        report = {
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'checks': checks,
            'browser_errors': errors,
            'real_live_tested': False,
            'scope': 'Synthetic live eligibility/stale state with genuine historical replay target. This verifies navigation contracts only.',
        }
        (_bootstrap.ROOT / 'docs/verificari/race-control-replay-navigation-verification.json').write_text(
            json.dumps(report, indent=2) + '\n'
        )
        print(json.dumps(report, indent=2))
    finally:
        d.quit()


if __name__ == '__main__':
    main()
