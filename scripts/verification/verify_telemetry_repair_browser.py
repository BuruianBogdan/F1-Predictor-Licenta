"""Explicit HTTP fixtures for asynchronous telemetry UI regressions, not live evidence."""

import _bootstrap
import json, time
from datetime import datetime, timezone
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def main():
    back = 'http://127.0.0.1:5000'
    front = 'http://127.0.0.1:8090'
    catalog = requests.get(back + '/race-control/211/catalog', timeout=25).json()
    session = next(s for s in catalog['sessions'] if s['code'] == 'Q')
    at = datetime.fromisoformat(session['date_start']).timestamp() + 600
    frame = requests.get(
        back + f"/race-control/211/{session['session_key']}/frame",
        params={'mode': 'REPLAY', 'at': at, 'driver': 3},
        timeout=25,
    ).json()
    payload = {'catalog': catalog, 'frame': frame, 'at': at, 'key': session['session_key']}
    bridge = '''window.__telemetry={payload:PAYLOAD,calls:0,phase:'loading',delay:false};
    localStorage.setItem('rc-favorite','VER');const original=window.fetch;
    window.fetch=async function(url,opts){const u=String(url),state=window.__telemetry,p=state.payload;
      if(u.includes('/race-control/api/211/catalog'))return new Response(JSON.stringify(p.catalog));
      if(u.includes('/'+p.key+'/prepare'))return new Response(JSON.stringify({status:'SUCCESS'}));
      if(!u.includes('/'+p.key+'/frame?'))return original(url,opts);
      state.calls++;const f=structuredClone(p.frame),n=Number(new URL(u,location.origin).searchParams.get('driver'))||3;
      f.selected={...f.selected,...f.rows.find(r=>r.driver_number===n)};
      const t=p.at-.1;f.at=p.at;f.telemetry_context={provider:'EXPLICIT_TEST_FIXTURE',sample_at:t,invalid_fields:[],state:'AVAILABLE',loading:true};
      if(state.phase==='loading'&&state.calls<3){f.telemetry=[];f.telemetry_status='LOADING';}
      else{f.telemetry_status='READY';f.telemetry=[[t,0,0,0,0,0,state.calls<5?null:0]];f.telemetry_context.loading=state.calls<5;}
      if(state.phase==='invalid'){f.telemetry=[[t,80,9,104,104,0,12000]];f.telemetry_context.invalid_fields=['n_gear','throttle','brake'];f.telemetry_context.loading=false;}
      if(state.phase==='no_positions'){f.locations={};f.positions_available=false;}
      if(state.delay)await new Promise(r=>setTimeout(r,1000));
      return new Response(JSON.stringify(f));};'''.replace('PAYLOAD', json.dumps(payload))
    options = webdriver.ChromeOptions()
    options.page_load_strategy = 'eager'
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1550,1200')
    options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    d = webdriver.Chrome(options=options)
    wait = WebDriverWait(d, 30)
    checks = []

    def check(name):
        checks.append({'check': name, 'status': 'VERIFIED_INTEGRATION', 'scope': 'explicit browser HTTP fixture'})

    def refresh():
        d.execute_script("document.getElementById('seek').dispatchEvent(new Event('input'))")

    try:
        d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': bridge})
        d.get(front + f'/race-control/211?session=Q&mode=REPLAY&autostart=true&paused=true&at={at}')
        wait.until(lambda b: 'Loading the selected' in b.find_element(By.ID, 'telemetry-note').text)
        assert d.find_element(By.ID, 'play-pause').text == '▶ Play'
        wait.until(
            lambda b: b.find_element(By.ID, 'car-speed').text == '0' and b.find_element(By.ID, 'car-rpm').text == '0'
        )
        assert d.execute_script('return window.__telemetry.calls') >= 5
        assert d.find_element(By.ID, 'car-gear').text == 'N'
        assert d.find_element(By.ID, 'car-inputs').text == 'Throttle 0% · Brake 0%'
        check('paused_async_loading_repolls_until_ready_and_same_timestamp_rpm_updates')
        d.execute_script("window.__telemetry.phase='invalid'")
        refresh()
        wait.until(lambda b: 'Invalid source' in b.find_element(By.ID, 'telemetry-note').text)
        assert d.find_element(By.ID, 'car-inputs').text == 'Throttle — · Brake —'
        assert d.find_element(By.ID, 'car-gear').text == '—'
        assert d.find_element(By.ID, 'car-speed').text == '80'
        check('invalid_104_pedals_and_gear_rejected_without_clipping_valid_channels')
        d.execute_script("window.__telemetry.phase='loading';window.__telemetry.delay=true")
        Select(d.find_element(By.ID, 'favorite-driver')).select_by_value('63')
        assert d.find_element(By.ID, 'car-speed').text == '—'
        wait.until(
            lambda b: b.find_element(By.ID, 'telemetry-note').get_attribute('data-driver') == '63'
            and b.find_element(By.ID, 'car-rpm').text == '0'
        )
        check('driver_switch_immediately_clears_old_values_before_delayed_response')
        d.execute_script("window.__telemetry.delay=false;window.__telemetry.phase='no_positions'")
        refresh()
        wait.until(
            lambda b: 'No current measured positions' in b.find_element(By.CSS_SELECTOR, '#track-empty strong').text
        )
        assert not d.find_elements(By.CSS_SELECTOR, '.rc-car:not([style*="display: none"])')
        check('timing_without_coordinates_has_explicit_map_unavailability')
        errors = [e for e in d.get_log('browser') if e['level'] == 'SEVERE' and 'favicon' not in e['message']]
        assert not errors, errors
        report = {
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'checks': checks,
            'browser_errors': errors,
            'real_active_live_tested': False,
        }
        (_bootstrap.ROOT / 'docs/verificari/race-control-telemetry-browser.json').write_text(
            json.dumps(report, indent=2) + '\n'
        )
        print(json.dumps(report, indent=2))
    finally:
        d.quit()


if __name__ == '__main__':
    main()
