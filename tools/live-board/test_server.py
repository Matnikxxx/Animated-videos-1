"""Run: python3 test_server.py"""
import datetime as dt, json, os, tempfile, time
import server as s

# request counter survives restarts and stops at the limit
p = os.path.join(tempfile.mkdtemp(), 'u.json')
b = s.Budget(p)
for _ in range(s.DAILY - s.KEEP):
    b.spend()
assert s.Budget(p).left() == 0
try:
    b.spend(); assert False
except s.OutOfRequests:
    pass
json.dump({'day': '2000-01-01', 'n': 99}, open(p, 'w'))
assert b.left() == s.DAILY - s.KEEP

# the checks fit inside one day's requests, for one league or two
for groups in (1, 2):
    left, t = 90, 0
    while t < s.MATCH_SECS:
        t += s.gap(left, max(600, s.MATCH_SECS - t), groups, 2); left -= groups
    assert left >= 0, (groups, left)

# Highlightly shapes, from the examples in its documentation
assert s.hl_score({'score': {'current': '2 - 1'}}) == [2, 1] and s.hl_score({}) == [0, 0]
e = s.hl_events([{'team': {'id': 9}, 'time': '45+1', 'type': 'Goal', 'player': 'M. Mamdouh'}], 9)[0]
assert e['side'] == 0 and e['min'] == '45+1'
assert s.hl_lineup({'initialLineup': [[{'number': 1, 'name': 'A'}]]}) is None

# OpenLigaDB: sides come from the running score, own goals included
k = (s.utcnow() - dt.timedelta(minutes=80)).isoformat()
g = [{'scoreTeam1': 0, 'scoreTeam2': 1, 'matchMinute': 5, 'goalGetterName': 'X', 'isOwnGoal': True},
     {'scoreTeam1': 1, 'scoreTeam2': 1, 'matchMinute': 30, 'goalGetterName': 'Y', 'isPenalty': True}]
m = s.ol_match({'matchDateTimeUTC': k, 'matchIsFinished': False, 'goals': g, 'matchResults': []})
assert m['score'] == [1, 1] and [x['side'] for x in m['events']] == [1, 0] and m['state'] == 'Second half'

# a full Highlightly match with a fake feed: goal gets its scorer, two matches share one check, loop ends
calls, n = [], [0]
def fake(path, **q):
    calls.append(path)
    if path.startswith('/lineups'): return {}
    if path.startswith('/events'): return [{'team': {'id': 1}, 'time': '10', 'type': 'Goal', 'player': 'Z'}]
    n[0] += 1
    st = {'description': 'Finished' if n[0] > 2 else 'First half', 'clock': 10, 'score': {'current': '1 - 0'}}
    return {'data': [{'id': 1, 'state': st}, {'id': 2, 'state': st}]}
s.hl, s.time.sleep = fake, lambda x: None
mk = lambda i: {'id': i, 'homeTeam': {'id': 1}, 'league': {'id': 5}, 'date': k}
s.STATE[:] = [s.blank('a', 'b', k, ''), s.blank('c', 'd', k, '')]
s.hl_loop([(0, mk(1)), (1, mk(2))])
assert calls.count('/matches') == 3 and s.STATE[1]['events'][0]['player'] == 'Z' and s.STATE[0]['state'] == 'Finished'
print('ok')
