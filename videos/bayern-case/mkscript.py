"""Narration text -> script.json. After "|" is the pause after the line."""
import json, os
T = """
Slavia Prague had not won a Champions League game for nineteen years. Twenty-four games in a row. That's the longest run without a win the competition has ever seen.|.3
Then, on the eighth of December, they went to Munich. And they scored five.|.45
Now, this is Bayern Munich. In spring, they finished a season with a hundred and twenty-two league goals. No team in Germany had ever done that. They won the league, they won the cup, and their striker won the Ballon d'Or.|.35
Today they're fourth in Germany, and eighteenth in Europe. In just a few months.|.3
So what happened? I've got four suspects on this wall. And there's one clue that almost everyone walks straight past. We'll get to it at the end, because it turns the whole case around.|.7

First, let's go back over the timeline.|.3
August. Bayern open the season with five goals against Stuttgart. September. Five against Bodø, in Europe. Seven against Union Berlin.
At that point it looks like last season, all over again. Then comes October.|.3
Two two in Augsburg. Three three in Norway, against Viking. Two two with Arsenal. Two two with Dortmund.
They're still scoring. But look at the other number. They let in a goal in every single game they played that month.|.35
And then it gets worse. They lose in Lille. They lose five three to Slavia.
And that one hurts, because at this stage of the Champions League, Bayern hadn't lost a home game since December 2013. Forty games. Gone in one night.|.3
Five days later, they lose in Hoffenheim, three one.
From mid November to mid December, they win only two games out of seven.|.7

Suspect number one. The hospital.|.3
In November, against Cologne, Harry Kane goes down with an ankle injury. He needs surgery. He's not expected back until around February.
Before that, he'd played sixteen games this season. He had ten goals, and ten assists. So he wasn't only finishing the attacks. He was starting them, too.|.3
And he isn't alone. Manuel Neuer, foot. Jamal Musiala, thigh. In early December, one tracker counted fourteen Bayern players out.|.3
Fourteen. That's more than a whole team.|.4
So that's it, right? Case closed? Not quite.|.3
Because look at the date. Kane got hurt in November. The leaking started in October, when he was still playing.
And here's a number that surprised me. Since he joined, Bayern take about two point three points a game with Kane. And without him? Two. That's a drop. It isn't a collapse.
Injuries made it worse. But something was already wrong.|.7

Suspect number two. The empty chair.|.3
On the twenty-third of October, Bayern's coach, Vincent Kompany, was watching the reserves train. And he collapsed.|.3
He was taken to hospital, and he was stable. The club never said what caused it, and that's his business, so we're not going to guess.
But for about three weeks, in the middle of the season, his assistant ran the team.|.3
And did they fall apart? No. They won in Freiburg. They drew with Dortmund. They went to Atlético Madrid, and won two nil.
The worst results came after he was back. So you can't put this one on the empty chair.
The old boss of the club, Uli Hoeneß, defended him in public. He blamed the injuries.
But Kompany won't use any of it as an excuse. He said, as a Bayern coach, you have no excuses.|.7

Suspect number three. The way they play.|.3
Bayern want the ball all the time, and they want it high up the pitch. So the defenders push up, almost to the halfway line.
When it works, the other team can't breathe. When one pass goes wrong, there's half a pitch of empty grass behind them.|.35
So let's go back to that night against Slavia, and look at the numbers.
Bayern had seventy-one percent of the ball. They had twenty-three shots. Slavia had seven.|.3
Seven shots. Five on target. Five goals.|.45
In November and December, that's what everybody worked out. You don't have to play better than Bayern. You have to survive, and then run.|.3
And here's the thing. The warning was already there in spring. In the semi-final of the Champions League, Bayern scored five goals against Paris Saint-Germain, over two games. Five! And they still went out. Because they let in six.|.3
Back then, everybody called it a classic. Nobody called it a problem.|.35
And a plan like Slavia's only works if somebody gives you the ball. And that brings us to the last suspect.|.7

Suspect number four. Themselves.|.3
For Slavia's fifth goal, a Bayern defender gives the ball away. Five days later, in Hoffenheim, they give away two penalties, and lose the ball right before another goal.
Nobody cut them open there. They handed it over.|.3
Bayern's own sporting director, Max Eberl, said it. Everyone tries a bit for themselves alone. And that rarely works in football.|.35
That's what happens to a team that's used to winning five nil. When it goes wrong, every player tries to be the hero. And the gaps get bigger.|.3
Last season, if Bayern made a mistake, it didn't matter. They'd just score four more. This season, with Kane out, and the bench in hospital, every mistake costs points.|.7

So now we have the whole chain. The style leaves space. The mistakes open the door. And the injuries took away the players who used to cover it up.|.35
But I promised you one more clue. And it's this. The league table.|.45
Bayern have lost one league game all season. One. They're fourth. But they're two points off the top.|.35
Two points. And they have the best goal difference in Germany. Thirty-four scored, thirteen conceded.
And some of the players are coming back. Michael Olise already scored against Slavia. Alphonso Davies is on the bench again.
In their last game before Christmas, they beat Bremen, two nil. No drama. No goals conceded.|.3
Compare that to Leverkusen, who are first. They have thirty-one points. Bayern have twenty-nine. One good weekend, and the whole story changes.|.3
So the giant isn't dead. He's got a bad ankle, and he left the front door open.|.4
And to be fair, there's another way to read this. Four teams within two points of each other, in a league Bayern have won thirteen times in fourteen years. Maybe the real story isn't that Bayern got so bad. Maybe it's that somebody finally caught up.|.7

So here's my verdict. Not injuries. Not the coach. It's a team that plays with no safety net, and this autumn, it fell.|.35
And there are two dates that will prove me right or wrong. The twentieth, and the twenty-seventh of January. The last two games of the Champions League table. They're eighteenth now. The top eight go straight through. The rest have to survive a playoff.|.35
And after that, the league, with three teams in front of them, and no Kane until February.|.3
So you be the judge. Is this a bad autumn? Or is it the end of the Bayern we knew?
Tell me which suspect did it. One, two, three, or four. And if you want the next case, you know where to find me.
"""
L = []
for x in T.strip().split('\n'):
    if x:
        t, _, g = x.partition('|'); L.append(dict(id=len(L), text=t, gap=round(float(g or .15) * 1.3 + .85, 2)))
json.dump(dict(kokoro_voice='am_puck', kokoro_lang='en-us', kokoro_speed=.88, lines=L), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), ensure_ascii=False, indent=1)
print(len(L), sum(len(l['text'].split()) for l in L))
