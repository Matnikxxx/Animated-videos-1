"""Writes script.json: what is shown (text) and how the voice should say it (say)."""
import json, os, re
SAY = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'names.json')))
L = [
("Watch what the best team in Europe does with the first kick of a Champions League final.", .1),
("They kick it straight out. On purpose.", .35),
("Going into last season's final, ESPN had counted forty-three kick-offs like this. Not one led to a shot within a minute.", .25),
("So why does Luis Enrique keep doing it?", .35),
("Normally, you kick off, pass it back, and wait for the other team to come and press you.", .15),
("PSG flip that. The ball goes back to Vitinha, and he hits it long, out by the corner flag.", .2),
("But it has to cross the side line. If it goes over the end line, it's a goal kick, and the trick is dead. That happened to them against Inter Miami.", .25),
("Because a throw-in, that deep, is a horrible place to start.", .2),
("The man taking it is standing off the pitch. He can't pass it to himself. And he can only throw it as far as his arms allow.", .15),
("The line behind him works like an extra defender.", .2),
("So PSG push everybody up, and mark every short option.", .15),
("You've got the ball. And you've got nowhere to go.", .35),
("At the World Cup, everyone wanted a go. France. Morocco. The United States.", .2),
("Then researchers in Belgium counted twenty-three of these kicks. Only four won the ball back quickly, up near the goal.", .3),
("And PSG didn't even invent it. Luis Enrique admitted they copied Lyon.", .3),
("So it isn't really a trick to score. It's a trade. You give away the ball, and you take the pitch.", .3),
("Would you let your team do that, with the first kick of a final?", .5),
]
def say(s):
    for k in sorted(SAY, key=len, reverse=True): s = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", SAY[k][0], s)
    return s
if __name__ == '__main__':
    out = [dict(id=i, text=t, gap=g, **({'say': say(t)} if say(t) != t else {})) for i, (t, g) in enumerate(L)]
    json.dump(dict(lines=out), open(os.path.join(os.path.dirname(__file__), 'script.json'), 'w'), ensure_ascii=False, indent=1); print(sum(len(t.split()) for t, _ in L), 'words')
