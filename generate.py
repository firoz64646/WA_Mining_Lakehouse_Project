"""Deterministic, entirely synthetic event generator. No network activity."""
import random
from datetime import datetime, timedelta, timezone


def events():
    rng = random.Random(42)
    start = datetime(2026, 12, 10, tzinfo=timezone.utc)
    rows = []
    def add(asset, user, event, outcome, at):
        rows.append(dict(event_id=f'E{len(rows)+1:04}', asset_id=asset, user_id=user,
                         event_type=event, outcome=outcome, timestamp_utc=at.isoformat()))
    for i in range(240):
        add(f'A0{rng.randint(1,6)}', f'lab-user-{rng.randint(1,12):02}', 'login',
            'success', start + timedelta(minutes=i*4))
    for i in range(7):
        add('A02', 'lab-user-99', 'login', 'failure', start+timedelta(hours=18,seconds=i*30))
    add('A02','lab-user-99','login','success',start+timedelta(hours=18,minutes=4))
    add('A04','lab-user-04','privilege_change','success',start+timedelta(hours=19))
    add('A06','lab-service','backup','failure',start+timedelta(hours=20))
    return rows
