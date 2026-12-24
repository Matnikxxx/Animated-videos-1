"""Narration text -> script.json. NAMES maps the written name to the spelling the voice says correctly."""
import json, os, re
NAMES = json.load(open(os.path.join(os.path.dirname(__file__), '../../tools/names.json')))
T = """
Twenty-four goals. In seventeen league games. And he's not even supposed to be a striker.
This is Raphinha's season. And right now, nobody in Spain can live with him.|.3
He's seven goals clear of Kylian Mbappé. He's ahead of where Lionel Messi was, in the year Messi scored fifty.
And in September, the Ballon d'Or looked at the whole world, picked thirty players, and left him out.|.35
So how did a winger turn into the most dangerous number nine in Spain? There are three things he does that defenders can't solve. And then there's the big question. Can he really catch Messi?|.7

It starts with a problem. In the summer, Barcelona ran out of strikers.
Robert Lewandowski left. Ferran Torres left. They wanted Julián Álvarez, and they couldn't get him.
So the champions of Spain were about to start a season with nobody in the middle.|.3
Hansi Flick looked around his dressing room, and picked his left winger.
And he gave him something else, too. The captain's armband. No Brazilian had ever been Barcelona's captain before.|.3
First game. Elche, away. Raphinha wins a penalty, and scores it. Then he sets one up. Then he scores again. Five nil.
It looked like a nice little experiment. And then, the list came out.|.6

The eighth of September. Thirty names for the Ballon d'Or. A year earlier, he had finished fifth. This time, he wasn't on it at all.
Flick said he was far too good not to be there. The captain didn't say much. He just started scoring.|.3
The very next night, Feyenoord, in the Champions League. Two goals.
One week later, Racing Santander. Seven two. A hat-trick.
Three days after that, Sevilla. Another hat-trick. And this one was special, because every goal came from a different place.|.3
Number one. Barcelona are losing. The pass comes through, and he finishes with his right foot.
Number two. Yamal chips the ball across, and this time, it's his head.
Number three. Yamal slips him in behind, and he lifts it over the goalkeeper, with his left.
Right foot. Head. Left foot. They call that the perfect hat-trick.|.35
After the game, somebody brought up the Ballon d'Or list. And it was Sevilla's coach, the man who had just lost, who called it a joke.
Seven league games in, he had twelve goals. When Messi had his great start in 2017, he had eleven.|.7

So how is he doing it? Well, he doesn't play like a normal striker. And that's the whole point.
Thing one. He disappears.|.3
A normal number nine stands between the two centre backs. They can see him. They can touch him. They love that.
Raphinha walks away from them. He drops deep, or he drifts out to the side. And now those defenders have a question. Do we follow him, or do we stay?
If one of them follows, there's a hole behind him, and Yamal runs straight into it. If nobody follows, he gets the ball with time to turn.|.35
Thing two. He comes from the blind side.
Defenders watch the ball. So he starts his run behind their shoulder, the way a winger would. By the time they turn around, he's gone.|.35
And thing three is the one you never see in the highlights. It's what he does without the ball.
When Barcelona lose it, a lot of star forwards stop, and put their hands on their hips. Raphinha sprints at the man who has it.
Flick says the pressing starts with him, and the others follow. One man runs, and suddenly the whole team is running.
The defender rushes. The pass is bad. And Barcelona have the ball back, close to goal, against a team that isn't ready.|.3
Drift. Run. Press. Everybody knows it's coming. Stopping it is the hard part.|.6

One team did stop it. The twenty-fifth of October. The Clásico.
Barcelona had won nine league games in a row. Mbappé scores. Raphinha makes it one one. And then, in the eighty-seventh minute, Mbappé again. Real Madrid win.
So people started asking the obvious question. Was it just a hot start?|.4
He answered that in three weeks.|.5

The twenty-ninth of November. Deportivo. One goal just after half-time. One near the end. One in stoppage time. His third hat-trick of the season.
The fifth of December. Celta Vigo. He starts on the bench. He comes on, scores twice, and reaches a hundred goals for Barcelona.|.3
Three days later, Manchester City. Haaland makes it one one. Five minutes after that, Dani Olmo finds him, and he hits it low, into the corner. Two one.
And then, the nineteenth of December. Real Sociedad. Watch the clock.|.3
Thirty-four seconds. Goal.
Four minutes, forty-six seconds. A free kick, from an angle where everybody expects a cross. He shoots. Goal.|.3
Two goals inside five minutes. No Barcelona player had done that in the league since nineteen eighty-eight.|.7

So let's look at the numbers. This is the race to be top scorer in Spain, at Christmas. Mbappé, seventeen. Raphinha, twenty-four.
In all competitions, it's twenty-nine goals, in twenty-two games.|.35
Now, the big one. In 2012, Messi finished a league season with fifty goals. Nobody in Spain has ever matched it.
After his first seventeen games that season, Messi had seventeen. After his first seventeen, Raphinha has twenty-four.
But here's the part people forget. Messi then scored thirty-three more.
To catch him, Raphinha needs twenty-six, and there are twenty games left. That's more than one a game, every game, until the summer.|.6

And there is a case against him. Five of those twenty-four were penalties.
The chances he's had would normally give you around seventeen goals. He's seven above that. Great finishers can do that. Lucky ones can too, for a while.
He turned thirty this month. And his hamstring has let him down before.|.3
So, no, he probably won't get to fifty. But take away every single penalty, and he still has nineteen. That's more than Mbappé has with his.|.6

In August, he was the answer to a problem. A winger, filling an empty space.
By Christmas, Barcelona are eight points clear, and every defender in Spain is looking over his shoulder.|.35
So the next time somebody writes down the thirty best players in the world, here's my question. Is Raphinha on that list? Or is he at the top of it?
Tell me in the comments. And I'll see you in the next one.
"""
SAY = [('2017', 'twenty seventeen'), ('2012', 'twenty twelve'), ("Raphinha's", NAMES['Raphinha'][0] + "'s")] + [(k, v[0]) for k, v in sorted(NAMES.items(), key=lambda q: -len(q[0]))]
L = []
for x in T.strip().split('\n'):
    if not x: continue
    t, _, g = x.partition('|'); s = t
    for a, b in SAY: s = re.sub(rf'(?<!\w){re.escape(a)}(?!\w)', b, s)
    l = dict(id=len(L), text=t, gap=round(float(g or .15) * 1.3 + .42, 2))
    if s != t: l['say'] = s
    L.append(l)
json.dump(dict(kokoro_voice='am_puck', kokoro_lang='en-us', kokoro_speed=.88, lines=L), open(os.path.join(os.path.dirname(__file__), 'script.json'), 'w'), ensure_ascii=False, indent=1); print(len(L), 'lines', sum(len(l['text'].split()) for l in L), 'words')
