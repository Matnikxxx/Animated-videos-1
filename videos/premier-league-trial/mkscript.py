"""Narration text -> script.json. After "|" is the pause after the line."""
import json, os
T = """
The club that won six of the last ten Premier League titles was found guilty this season. A hundred and fourteen times.|.2
They say they're innocent, and they've appealed. The answer is due in January. So right now, nobody knows what happens to the biggest league in the world.|.3
And that's only one of its problems. It can cost up to seven hundred and thirty pounds to watch. Its six biggest clubs have lost eight managers in one year. And its most famous team is dead last.|.35
So today, I'm putting the Premier League on trial. Five charges. And at the end, one piece of evidence that could set it free.|.7

Charge one. It costs too much.|.3
Let's say you live in Britain, and you want to watch every game they show on TV. You need two different companies.
One football site added it all up. For the whole season, it can cost you as much as seven hundred and thirty pounds.|.3
And here's the strange part. That still isn't every game. There are three hundred and eighty matches in a season. Only about two hundred and seventy are shown.
Most of the missing ones kick off at three o'clock on a Saturday. And in Britain, live football isn't allowed on TV at that time.|.3
So a fan in New York can sit on the sofa and watch a match, that a fan who lives next to the stadium can't.|.35
Okay. So forget TV, and go to the stadium instead.
At Arsenal, the cheapest adult season ticket is one thousand, one hundred and seventy-one pounds. That's the cheapest one.
At Hoffenheim, in Germany, it's a hundred and fifty-eight euros. Same sport. Same ninety minutes.|.7

Charge two. Nobody gets any time.|.3
On New Year's Day, Enzo Maresca lost his job at Chelsea. Four days later, Ruben Amorim lost his at Manchester United.
February, Thomas Frank, Tottenham. March, Igor Tudor, the man who was filling in for him. April, Liam Rosenior, Chelsea again. He got about three months.
May. Pep Guardiola leaves Manchester City, after ten years. And Arne Slot is sacked by Liverpool, one year after winning them the league.
Then, in November, Michael Carrick, at Manchester United. Eight managers. Six clubs. One year.|.35
And guess who replaced Guardiola? Enzo Maresca. The first man on the list is already back, at a bigger job.|.3
So how is a team supposed to get good at anything? Every new manager wants new players, and a new style. By the time it starts to work, he's gone.|.3
Just look at Manchester United. Two wins in sixteen games. Bottom of the table at Christmas, for the first time since 1936.
They changed the manager in November. And they're still last.|.7

Charge three. The video referee.|.3
The twenty-ninth of November. Arsenal against Manchester City. They're first and second in the table today. It finishes two two.
Then the league's own panel looks at it again. And they say Arsenal's equaliser should not have counted. There was a foul on the goalkeeper.
And in stoppage time, City should have had a penalty, for handball. Everybody on the panel agreed.|.3
Two big mistakes. In the biggest game of the season. With a video referee watching the whole thing.|.35
After twelve rounds, the panel had counted nine video mistakes. And seven of them came in just four rounds of games.
But here's what's funny. The same panel says that after video, ninety-seven percent of the big decisions are right.|.3
Ninety-seven percent! And it still feels broken. Because you wait to celebrate a goal, and half the stadium doesn't know what it's waiting for.|.7

Charge four. The stars are somewhere else.|.3
Erling Haaland has fifteen league goals. The next best player in the league has ten.
In Spain, Raphinha has twenty-four. He used to play for Leeds.|.3
And when the Ballon d'Or was handed out this year, there was exactly one Premier League player in the top ten. It was Haaland again.
So take one man out of this league, and ask yourself. Who are you paying seven hundred and thirty pounds to see?|.7

And charge five. The big one. Is it even fair?|.35
In February 2023, the Premier League charged Manchester City with breaking its money rules. A hundred and fifteen charges.
This September, after more than three and a half years, the answer came back. Guilty, on a hundred and fourteen.|.3
The report is nine hundred and fifty-eight pages long. It says the club made its income look hundreds of millions of pounds bigger than it really was, between 2009 and 2018.
City say that's wrong. They say they have the proof, and that the judges made clear mistakes.|.3
The appeal finished on the twenty-first of December. The judges have thirty days. If City lose, they could lose points. In the worst case, they could even be thrown out of the league.|.35
So think about that. There are children who grew up watching those seasons. And they still don't know if the results will stand.|.7

So, five charges. It looks pretty bad. But I promised you one piece of evidence. And here it is.|.35
The football.|.4
This summer, they changed the rules, to stop players wasting time on throw-ins and goal kicks. And after five weeks, the ball was in play more than in any season since 2021.
Goals are up. Last season, there were two point seven five in every game. This season, it's two point eight four.
Everybody complained about corners and long throws. Well, goals from set pieces are down. And in the first few weeks, goals from long range nearly doubled.|.35
And look at this table. Brighton are third. Leeds are fifth. Hull City, who came up in the summer, are ninth. And Chelsea, who paid a hundred and seventeen million for one player, are below them.
On any given weekend, you really don't know who's going to win. Ask a fan in Germany how that feels.|.6

So here's my verdict.|.35
The football? Not guilty. It's fast, it's wild, and it's hard to guess.
Everything around the football? Guilty. The price. The panic. The waiting. And a money case that took nearly four years.|.35
The Premier League doesn't suck because the game got worse. It sucks because the people running it keep standing in front of the game.|.35
And that's actually good news. You can't fix bad football with a phone call. But you can lower a price. You can give a manager two years. You can explain a decision out loud.|.6
Now it's your turn. You're the jury. If you could change one single thing about the Premier League tomorrow, what would it be?
Tell me in the comments. And I'll see you in the next one.
"""
L = []
for x in T.strip().split('\n'):
    if x:
        t, _, g = x.partition('|'); L.append(dict(id=len(L), text=t, gap=round(float(g or .15) * 1.3 + .42, 2)))
json.dump(dict(kokoro_voice='am_puck', kokoro_lang='en-us', kokoro_speed=.88, lines=L), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), ensure_ascii=False, indent=1)
print(len(L), sum(len(l['text'].split()) for l in L))
