"""Canonical telemetry source, cache identity and event-time regressions."""

import copy, gzip, json, time
import pytest
from data_sources.timing.car_telemetry import channels, normalize_series, cached_series, cache_payload, frame_quality
from data_sources.timing.timing_contract import utc_iso
from test_timing_integration import live_service, compressed

META = {'session_key': 7, 'date_start': utc_iso(10000), 'date_end': utc_iso(11000)}


@pytest.mark.parametrize(
    'value,expected',
    [(0, 0.0), (100, 100.0), (104, None), (-1, None), ('bad', None), (float('nan'), None), (None, None)],
)
def test_throttle_range_rejects_without_clipping(value, expected):
    assert channels({'throttle': value})[0][2] == expected


@pytest.mark.parametrize(
    'value,expected',
    [(False, 0.0), (True, 100.0), (0, 0.0), (1, 100.0), (100, 100.0), (104, None), (50, None), (None, None)],
)
def test_explicit_binary_brake(value, expected):
    assert channels({'brake': value})[0][3] == expected


def test_zero_channels_missing_and_malformed_are_distinct():
    assert channels({'speed': 0, 'rpm': 0, 'n_gear': 0, 'throttle': 0, 'brake': False})[0] == [
        0.0,
        0,
        0.0,
        0.0,
        None,
        0.0,
    ]
    assert channels({'speed': False, 'rpm': 'bad', 'n_gear': 3.5})[0] == [None] * 6


@pytest.mark.parametrize('provider', ['openf1_historical', 'fastf1_historical', 'public_signalr'])
def test_provider_sample_contract_and_scope(provider):
    values, q = normalize_series(
        [
            {
                'session_key': 7,
                'driver_number': 3,
                'date': utc_iso(10020),
                'speed': 0,
                'rpm': 0,
                'throttle': 104,
                'brake': 104,
            },
            {'session_key': 8, 'driver_number': 3, 'date': utc_iso(10021), 'speed': 250},
            {'session_key': 7, 'driver_number': 4, 'date': utc_iso(10021), 'speed': 250},
            {'date': utc_iso(500), 'speed': 123},
            [10010, 20, 1, 0, False, 0, 4000],
        ],
        META,
        3,
        provider,
    )
    assert len(values) == 2 and values[0][0] == 10010 and values[1][1] == 0 and values[1][6] == 0
    assert values[1][3:5] == [None, None] and q['outside_session_or_identity'] == 3
    assert q['invalid_counts'] == {'throttle': 1, 'brake': 1}


def test_legacy_six_column_cache_does_not_shift_rpm_and_rejects_wrong_identity():
    values, q = cached_series([[10020, 0, 0, 104, 104, None]], META, 3, 'openf1_historical')
    assert values == [[10020, 0.0, 0, None, None, None, None]] and q['requires_rpm_refresh']
    payload = cache_payload(values, q)
    assert cached_series(payload, META, 3, 'openf1_historical')[1]['invalid_counts']['brake'] == 1
    for changed in ({'session_key': 9}, {'driver_number': 4}, {'schema_version': 999}, {'provider': 'other'}):
        with pytest.raises(ValueError):
            cached_series({**payload, **changed}, META, 3, 'openf1_historical')
    with pytest.raises(ValueError):
        cached_series({**payload, 'samples': [[10020, 0, 0, 0, 0, 0]]}, META, 3, 'openf1_historical')


def test_historical_positions_reject_cross_session_times_unknown_driver_and_malformed(monkeypatch):
    from services.race_control.race_control_service import RaceControlService

    s = RaceControlService()
    data = {
        'meta': META,
        'drivers': [{'driver_number': 3}],
        'events': {},
        'telemetry': {},
        'track': None,
        'complete_archive': True,
        '_media_checked': True,
        '_extent_checked': True,
        'locations': {
            '3': [[10020, 10, 20], [10010, 12, 22], [10015, True, 0], [10020, 10, 20], [1, 99, 99], [20000, 99, 99]],
            '99': [[10010, 30, 40]],
        },
    }
    monkeypatch.setattr(s, 'datasets', {7: data})
    loaded = s.load(7)
    assert list(loaded['locations']) == ['3'] and loaded['locations']['3'] == [[10010, 12, 22], [10020, 10, 20]]


def test_live_channels_reject_anomaly_out_of_order_and_future_and_decode_one(monkeypatch):
    service, data, now = live_service(monkeypatch)

    def entry(t, brake):
        return compressed(
            {
                'Entries': [
                    {'Utc': utc_iso(t), 'Cars': {'3': {'Channels': {'0': 0, '2': 0, '3': 0, '4': 104, '5': brake}}}}
                ]
            }
        )

    service.ingest_public(700, 'CarData.z', entry(now - 2, 104))
    assert data['telemetry']['3'][0][1:] == [0.0, 0, None, None, None, 0.0]
    service.ingest_public(700, 'CarData.z', entry(now - 1, 1))
    assert data['telemetry']['3'][-1][4] == 100
    before = copy.deepcopy(data['telemetry'])
    service.ingest_public(700, 'CarData.z', entry(now - 10, 0))
    service.ingest_public(700, 'CarData.z', entry(now + 10, 0))
    assert data['telemetry'] == before


def test_quality_uses_only_the_applicable_sample():
    points, q = normalize_series(
        [[10020, 0, 0, 104, 104, 0, 0], [10030, 200, 5, 100, 0, 10, 12000]], META, 3, 'openf1_historical'
    )
    data = {'complete_archive': True, 'telemetry_quality': {'3': q}}
    early = frame_quality(data, 3, 10021, points[:1], 'READY')
    assert (
        early['age_seconds'] == 1 and early['sample_at'] == 10020 and early['invalid_fields'] == ['throttle', 'brake']
    )
    assert frame_quality(data, 3, 10040, points, 'READY')['state'] == 'STALE'


def test_old_disk_cache_migrates_scoped_keeps_backup_and_refreshes_rpm(monkeypatch, tmp_path):
    from services.race_control.race_control_service import RaceControlService

    service = RaceControlService()
    monkeypatch.setattr(service, 'cache_dir', tmp_path)
    monkeypatch.setattr(service, 'telemetry_jobs', {})
    monkeypatch.setattr(service, 'telemetry_retry', {})
    path = tmp_path / '7-car-3.json.gz'
    with gzip.open(path, 'wt') as f:
        json.dump([[10020, 0, 0, 104, 104, 0]], f)

    class Provider:
        calls = 0

        def fetch(self, *args):
            self.calls += 1
            return [
                {
                    'session_key': 7,
                    'driver_number': 3,
                    'date': utc_iso(10020),
                    'speed': 0,
                    'rpm': 4500,
                    'brake': False,
                    'throttle': 0,
                }
            ]

    provider = Provider()
    monkeypatch.setattr(service, 'provider', provider)
    data = {'meta': META, 'telemetry': {}}
    service.telemetry(data, 3)
    deadline = time.monotonic() + 3
    while service.telemetry_jobs[7, 3] == 'LOADING' and time.monotonic() < deadline:
        time.sleep(0.01)
    assert service.telemetry_jobs[7, 3] == 'READY' and provider.calls == 1
    assert data['telemetry']['3'][0][6] == 4500 and path.with_name(path.name + '.legacy').exists()
    assert json.load(gzip.open(path, 'rt'))['schema_version'] == 2
