from app.model import snapshot


def test_snapshot():
    vehicles = snapshot(1700000000)
    assert len(vehicles) == 50
    assert len({v['id'] for v in vehicles}) == 50
    assert all(0 <= v['fuel'] <= 100 and -90 <= v['lat'] <= 90 and -180 <= v['lon'] <= 180 for v in vehicles)


def test_motion_and_alerts():
    a, b = snapshot(1700000000), snapshot(1700000030)
    assert a[0]['lat'] != b[0]['lat']
    assert any(v['alert'] != 'OK' for v in a)
    assert all(v['alert'] in ('OK','Low fuel','Engine hot') for v in a)
