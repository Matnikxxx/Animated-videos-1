"""Writes script.json: what is shown (text) and how the voice should say it (say)."""
import json, os, re
SAY = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'names.json')))
L = [
("The deadliest corner in Premier League history has just disappeared.", .2),
("Last season, Arsenal scored nineteen goals from corners. An all-time league record.", .2),
("This season, after eleven games, they had just one.", .35),
("So who broke it?", .35),
("Here's the trick. Gabriel starts far out, away from the crowd.", .15),
("His teammates pack in tight around the goalkeeper. And one of them blocks the man marking Gabriel.", .15),
("Then Declan Rice bends the ball in, right on top of the goal.", .15),
("The keeper is stuck. Gabriel has a free run. Goal.", .4),
("So what changed? First, the referees. They were told to get tougher on holding at corners.", .25),
("Second, the wrong heads. This whole trick is built to find Gabriel. But in the first seven games, he got to the ball first just once.", .25),
("And third, bad luck. In those eleven games, their corners were worth about two and a half goals. They scored one.", .3),
("It isn't only them. By November, corner goals across the league were down by about forty percent.", .35),
("But here's the crazy part. At Christmas, Arsenal were still top. Six points clear.", .3),
("Because now they score from open play instead. More than last season.", .2),
("Everybody got ready for the corner. And Arsenal stopped needing it.", .35),
("So, is the corner dead? Or is it just sleeping?", .5),
]
def say(s):
    for k in sorted(SAY, key=len, reverse=True): s = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", SAY[k][0], s)
    return s
if __name__ == '__main__':
    out = [dict(id=i, text=t, gap=g, **({'say': say(t)} if say(t) != t else {})) for i, (t, g) in enumerate(L)]
    json.dump(dict(lines=out), open(os.path.join(os.path.dirname(__file__), 'script.json'), 'w'), ensure_ascii=False, indent=1); print(sum(len(t.split()) for t, _ in L), 'words')
