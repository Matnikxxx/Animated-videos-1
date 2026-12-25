#!/usr/bin/env python3
"""Live match board: reads free football feeds and serves board.html for OBS.

  python3 server.py find 2026-12-26 "Premier League" England   list matches (1 Highlightly request)
  python3 server.py find-german bl1                            list the current Bundesliga round (no key)
  python3 server.py run hl:1234567 hl:1234568                  one or two matches: hl: Highlightly, ol: OpenLigaDB
  python3 server.py demo                                       a fast made-up match, no key needed
"""
import datetime as dt, json, os, random, re, sys, threading, time
import urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
HL, OL = 'https://soccer.highlightly.net', 'https://api.openligadb.de'
DAILY, KEEP = 100, 3            # Highlightly free plan; KEEP requests are never spent
MATCH_SECS = 115 * 60           # kick-off to final whistle, with half-time and stoppages
DONE = {'Finished', 'Finished after penalties', 'Finished after extra time', 'Postponed',
        'Cancelled', 'Abandoned', 'Awarded'}
PAUSED = {'Half time', 'Break time', 'Suspended', 'Interrupted'}
GOALS = {'Goal', 'Penalty', 'Own Goal'}
STATE, LOCK = [], threading.Lock()


def utcnow():
    return dt.datetime.now(dt.timezone.utc)


def when(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


class OutOfRequests(Exception):
    pass


class Budget:
    """Counts today's Highlightly requests in a file, so a restart cannot overspend."""
    def __init__(self, path=os.path.join(HERE, '.usage.json')):
        self.path = path

    def used(self):
        try:
            d = json.load(open(self.path))
            return d['n'] if d['day'] == utcnow().date().isoformat() else 0
        except (OSError, ValueError, KeyError):
            return 0

    def left(self):
        return max(0, DAILY - KEEP - self.used())

    def spend(self):
        if not self.left():
            raise OutOfRequests('Highlightly requests for today are used up (resets at midnight UTC)')
        n = self.used() + 1
        with open(self.path, 'w') as f:
            json.dump({'day': utcnow().date().isoformat(), 'n': n}, f)


BUDGET = Budget()


def get(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'live-match-board/1.0', **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def key():
    k = os.environ.get('HIGHLIGHTLY_KEY', '')
    p = os.path.join(HERE, '.highlightly_key')
    if not k and os.path.exists(p):
        k = open(p).read().strip()
    if not k:
        sys.exit('No Highlightly key. Save it in tools/live-board/.highlightly_key')
    return k


def hl(path, **q):
    BUDGET.spend()
    return get(HL + path + ('?' + urllib.parse.urlencode(q) if q else ''), {'x-rapidapi-key': key()})


# ---- feed answers -> one shape for the board ----
def hl_score(state):
    m = re.match(r'\s*(\d+)\s*-\s*(\d+)', ((state.get('score') or {}).get('current') or ''))
    return [int(m[1]), int(m[2])] if m else [0, 0]


def hl_events(raw, home_id):
    # shortcut: Highlightly's docs do not say whose team id an own goal carries; the score never uses it
    return [{'min': str(e.get('time', '')), 'type': e['type'], 'side': 0 if e['team']['id'] == home_id else 1,
             'player': e.get('player') or '', 'assist': e.get('assist') or '',
             'out': e.get('substituted') or ''} for e in raw]


def hl_lineup(t):
    rows = [[{'n': p['number'], 'name': p['name']} for p in row] for row in t.get('initialLineup') or []]
    return rows if sum(map(len, rows)) == 11 else None


def ol_match(m):
    goals = sorted((g for g in m.get('goals') or [] if g.get('scoreTeam1') is not None),
                   key=lambda g: g['scoreTeam1'] + g['scoreTeam2'])
    ev, a, b = [], 0, 0
    for g in goals:
        side = 0 if g['scoreTeam1'] > a else 1
        a, b = g['scoreTeam1'], g['scoreTeam2']
        kind = 'Own Goal' if g.get('isOwnGoal') else 'Penalty' if g.get('isPenalty') else 'Goal'
        ev.append({'min': str(g.get('matchMinute') or ''), 'type': kind, 'side': side,
                   'player': g.get('goalGetterName') or '', 'assist': '', 'out': ''})
    for r in m.get('matchResults') or []:
        if r.get('resultTypeID') == 2:
            a, b = r['pointsTeam1'], r['pointsTeam2']
    gone = (utcnow() - when(m['matchDateTimeUTC'])).total_seconds() / 60
    if m['matchIsFinished']:
        s, clock = 'Finished', None
    elif gone < 0:
        s, clock = 'Not started', None
    # The feed has no clock. This one is worked out from the kick-off time, so the board marks it "about".
    elif gone < 47:
        s, clock = 'First half', max(1, min(45, int(gone) + 1))
    elif gone < 63:
        s, clock = 'Half time', 45
    else:
        s, clock = 'Second half', min(90, int(gone) - 17)
    return {'state': s, 'clock': clock, 'about': True, 'score': [a, b], 'events': ev}


def blank(home, away, kick, feed):
    return {'home': home, 'away': away, 'kickoff': kick, 'feed': feed, 'state': 'Not started', 'clock': None,
            'about': False, 'score': [0, 0], 'events': [], 'lineups': [None, None], 'updated': 0, 'note': ''}


def put(i, **kw):
    with LOCK:
        STATE[i].update(kw, updated=time.time())


def gap(left, secs, groups, matches):
    """Seconds between score checks so the requests last until the final whistle."""
    extra = matches * (3 + int(secs / 60 / 15))        # goal, card and substitution look-ups
    return max(60, secs * groups / max(1, left - extra))


# ---- feed loops ----
def hl_loop(jobs):
    """jobs: [(board index, first full match answer)]. Matches in one league share each score check."""
    info = {m['id']: {'i': i, 'home': m['homeTeam']['id'], 'league': m['league']['id'],
                      'date': when(m['date']).date().isoformat(), 'kick': when(m['date']), 'state': 'Not started',
                      'score': None, 'ev_at': 0, 'tries': 0, 'line_at': 0, 'lines': 0} for i, m in jobs}
    fails = 0
    while True:
        live = {k: v for k, v in info.items() if v['state'] not in DONE}
        if not live:
            return
        try:
            now = utcnow()
            for mid, v in live.items():
                mins = (v['kick'] - now).total_seconds() / 60
                if v['lines'] < 3 and mins < 35 and time.time() - v['line_at'] > 900:
                    v['line_at'], v['lines'] = time.time(), v['lines'] + 1
                    d = hl(f'/lineups/{mid}')
                    if isinstance(d, list):
                        d = d[0] if d else {}
                    L = [hl_lineup(d.get('homeTeam') or {}), hl_lineup(d.get('awayTeam') or {})]
                    if any(L):
                        put(v['i'], lineups=L)
                        v['lines'] = 3
            wait = min((v['kick'] - now).total_seconds() for v in live.values())
            if wait > 0:
                time.sleep(min(wait, 300))
                continue
            groups = {(v['league'], v['date']) for v in live.values() if v['kick'] <= now}
            for league, date in groups:
                for m in hl('/matches', leagueId=league, date=date)['data']:
                    v = live.get(m['id'])
                    if not v:
                        continue
                    st, sc = m['state'], hl_score(m['state'])
                    put(v['i'], state=st['description'], clock=st.get('clock'), score=sc, note='')
                    changed = sc != (v['score'] or [0, 0]) or st['description'] != v['state']
                    v['score'], v['state'] = sc, st['description']
                    known = sum(e['type'] in GOALS for e in STATE[v['i']]['events'])
                    if changed:
                        v['tries'] = 0
                    behind = known < sum(sc) and v['tries'] < 4
                    if st['description'] != 'Not started' and (changed or behind or time.time() - v['ev_at'] > 900):
                        v['ev_at'], v['tries'] = time.time(), v['tries'] + 1
                        put(v['i'], events=hl_events(hl(f"/events/{m['id']}"), v['home']))
            fails = 0
            live = [v for v in live.values() if v['state'] not in DONE]
            if live and all(v['state'] in PAUSED for v in live):
                time.sleep(180)
                continue
            last = max((v['kick'] for v in live), default=now)
            secs = max(600, MATCH_SECS - (now - last).total_seconds())
            time.sleep(gap(BUDGET.left(), secs, max(1, len(groups)), max(1, len(live))))
        except OutOfRequests as e:
            for v in live.values():
                put(v['i'], note=str(e))
            return
        except Exception as e:                          # a feed hiccup must not stop the stream
            fails += 1
            print('Highlightly:', e, flush=True)
            for v in live.values():
                with LOCK:
                    STATE[v['i']]['note'] = 'Waiting for the feed'
            time.sleep(min(600, 60 * 2 ** fails))


def ol_loop(i, mid):
    fails = 0
    while True:
        try:
            m = get(f'{OL}/getmatchdata/{mid}')
            s = ol_match(m)
            put(i, note='', **s)
            fails = 0
            if s['state'] in DONE:
                return
            until = (when(m['matchDateTimeUTC']) - utcnow()).total_seconds()
            time.sleep(min(until, 1800) if until > 0 else 60 + random.random() * 5)
        except Exception as e:
            fails += 1
            print('OpenLigaDB:', e, flush=True)
            with LOCK:
                STATE[i]['note'] = 'Waiting for the feed'
            time.sleep(min(600, 30 * 2 ** fails))


DEMO = [('4', 'Yellow Card', 1, 'A. Novak', ''), ('11', 'Goal', 0, 'L. Costa', ''), ('27', 'Goal', 1, 'T. Berg', ''),
        ('38', 'Penalty', 1, 'T. Berg', ''), ('61', 'Substitution', 0, 'K. Diallo', 'J. Reyes'),
        ('66', 'Goal', 0, 'K. Diallo', ''), ('74', 'Red Card', 1, 'A. Novak', ''), ('88', 'Goal', 0, 'L. Costa', '')]


def demo_loop(i, speed, start=0):
    r = random.Random(i)
    sur = 'Smith,Okoro,Lund,Rossi,Haas,Meyer,Santos,Kaya,Ito,Marsh,Dubois,Kane,Pavic,Lopez,Adler'.split(',')
    r.shuffle(sur)
    names = [['M. Hall', 'J. Reyes', 'L. Costa'], ['P. Stone', 'A. Novak', 'T. Berg']]
    L = []
    for side, shape in enumerate(([1, 4, 3, 3], [1, 4, 4, 2])):
        k, rows = 0, []
        for q, c in enumerate(shape):
            row = []
            for j in range(c):
                k += 1
                nm = f'{r.choice("ABCDE")}. {sur[(k + side * 7) % 15]}'
                if q == 0: nm = names[side][0]
                if q == 1 and j == 1: nm = names[side][1]
                if q == len(shape) - 1 and j == c // 2: nm = names[side][2]
                row.append({'n': k, 'name': nm})
            rows.append(row)
        L.append(rows)
    put(i, lineups=L)
    t0 = time.time()
    while True:
        m = start + (time.time() - t0) * speed / 60
        ev = [dict(zip(('min', 'type', 'side', 'player', 'out'), e), assist='') for e in DEMO if int(e[0]) <= m]
        sc = [sum(e['type'] in GOALS and e['side'] == s for e in ev) for s in (0, 1)]
        st = 'First half' if m < 46 else 'Half time' if m < 50 else 'Second half' if m < 95 else 'Finished'
        put(i, state=st, clock=int(min(90, m)) if st != 'Half time' else 45, score=sc, events=ev)
        if st == 'Finished':
            return
        time.sleep(.5)


# ---- web page ----
class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/state':
            with LOCK:
                body = json.dumps({'now': time.time(), 'matches': STATE}).encode()
            kind = 'application/json'
        elif self.path.split('?')[0] == '/':
            body, kind = open(os.path.join(HERE, 'board.html'), 'rb').read(), 'text/html; charset=utf-8'
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def serve():
    port = int(os.environ.get('PORT', 8080))
    print(f'Board: http://localhost:{port}/   (one match only: /?m=1 or /?m=2)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), Page).serve_forever()


def spawn(f, *a):
    threading.Thread(target=f, args=a, daemon=True).start()


def main(a):
    if a[:1] == ['find'] and len(a) in (3, 4):
        q = {'date': a[1], 'leagueName': a[2], **({'countryName': a[3]} if len(a) > 3 else {})}
        for m in hl('/matches', **q)['data']:
            print(f"hl:{m['id']}  {m['date']}  {m['homeTeam']['name']} v {m['awayTeam']['name']}  "
                  f"({m['league']['name']}, {m['state']['description']})")
        print('Requests left today:', BUDGET.left())
    elif a[:1] == ['find-german']:
        for m in get(f"{OL}/getmatchdata/{a[1] if len(a) > 1 else 'bl1'}"):
            print(f"ol:{m['matchID']}  {m['matchDateTimeUTC']}  {m['team1']['teamName']} v {m['team2']['teamName']}")
    elif a[:1] == ['demo']:
        for i, (h, w) in enumerate([('Harbour City', 'North End'), ('Red Valley', 'Lakeside')]):
            STATE.append(blank(h, w, '', 'demo'))
            spawn(demo_loop, i, float(os.environ.get('SPEED', 40)), 0 if i == 0 else 20)
        serve()
    elif a[:1] == ['run'] and 1 <= len(a[1:]) <= 2 and all(re.fullmatch(r'(hl|ol):\d+', x) for x in a[1:]):
        jobs, ol = [], []
        for i, x in enumerate(a[1:]):
            feed, mid = x.split(':')
            if feed == 'hl':
                m = hl(f'/matches/{mid}')
                m = m[0] if isinstance(m, list) else m
                STATE.append(blank(m['homeTeam']['name'], m['awayTeam']['name'], m['date'], 'Highlightly'))
                jobs.append((i, m))
            else:
                m = get(f'{OL}/getmatchdata/{mid}')
                STATE.append(blank(m['team1']['shortName'] or m['team1']['teamName'],
                                   m['team2']['shortName'] or m['team2']['teamName'],
                                   m['matchDateTimeUTC'], 'OpenLigaDB'))
                ol.append((i, mid))
        if jobs:
            spawn(hl_loop, jobs)
        for j in ol:
            spawn(ol_loop, *j)
        serve()
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
