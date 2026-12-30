import gzip, json
from datetime import datetime, timezone
import pytest
from services.race_control.race_control_service import RaceControlService


def archive(directory, key, name='Race', day='2025-04-12', complete=True):
    data = {
        'meta': {
            'session_key': key,
            'session_name': name,
            'date_start': day + 'T14:00:00+00:00',
            'date_end': day + 'T16:00:00+00:00',
        },
        'complete_archive': complete,
        'drivers': [{'driver_number': 3}],
        'events': {'laps': [{'driver_number': 3}]},
        'locations': {'3': [[1, 2, 3]]},
    }
    with gzip.open(directory / f'{key}-v1.json.gz', 'wt') as f:
        json.dump(data, f)


def test_no_archives_does_not_invent_availability(race_field, monkeypatch, tmp_path):
    s = RaceControlService()
    monkeypatch.setattr(s, 'cache_dir', tmp_path)
    assert s.replays(72)['sessions'] == [] and s.replays(72)['calendar_url'] == '/races'


def test_verified_archives_same_weekend_first_other_gp_and_bad_files_excluded(race_field, monkeypatch, tmp_path):
    s = RaceControlService()
    monkeypatch.setattr(s, 'cache_dir', tmp_path)
    archive(tmp_path, 7)
    archive(tmp_path, 8, 'Qualifying', '2025-04-11')
    archive(tmp_path, 9, 'Race', '2025-03-29')
    archive(tmp_path, 10, complete=False)
    (tmp_path / '11-v1.json.gz').write_bytes(b'corrupt')
    rows = s.replays(72)['sessions']
    assert [r['session_key'] for r in rows] == [7, 8, 9]
    assert rows[0]['same_weekend'] and rows[1]['same_weekend'] and not rows[2]['same_weekend']
    assert all(r['availability'] == 'VERIFIED_LOCAL_ARCHIVE' for r in rows)
    assert len(s.replays(4)['sessions']) == 3


def test_future_and_wrong_cache_identity_are_not_offered(race_field, monkeypatch, tmp_path):
    s = RaceControlService()
    monkeypatch.setattr(s, 'cache_dir', tmp_path)
    archive(tmp_path, 7)
    (tmp_path / '7-v1.json.gz').rename(tmp_path / '8-v1.json.gz')
    archive(tmp_path, 9, 'Race', '2099-01-01')
    assert s.replays(72)['sessions'] == []


def test_return_live_is_revalidated_not_inferred_from_old_browser_state(race_field, monkeypatch, tmp_path):
    s = RaceControlService()
    monkeypatch.setattr(s, 'cache_dir', tmp_path)
    monkeypatch.setattr(s, 'session', lambda *args: {'live_allowed': True, 'code': 'R', 'session_name': 'Race'})
    assert s.replays(72, 4, 700)['return_live']['race_id'] == 4
    monkeypatch.setattr(s, 'session', lambda *args: {'live_allowed': False})
    assert s.replays(72, 4, 700)['return_live'] is None
    monkeypatch.setattr(s, 'catalog', lambda *args: {'sessions': []})
    with pytest.raises(ValueError):
        RaceControlService.session(s, 72, 999)


def test_saved_replay_catalog_survives_unavailable_schedule_source(race_field, monkeypatch, tmp_path):
    s = RaceControlService()
    monkeypatch.setattr(s, 'cache_dir', tmp_path)
    monkeypatch.setattr(s, 'catalogs', {})
    archive(tmp_path, 7)

    class Unavailable:
        def fetch(self, *args):
            raise ValueError('offline fixture')

    monkeypatch.setattr(s, 'provider', Unavailable())
    catalog = s.catalog(72)
    assert catalog['sessions'][0]['session_key'] == 7 and catalog['sessions'][0]['replay_allowed']
    assert not catalog['sessions'][0]['live_allowed'] and 'local archive' in catalog['error']
