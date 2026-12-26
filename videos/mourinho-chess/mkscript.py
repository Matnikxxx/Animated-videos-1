"""Narration text -> script.json. After "|" is the pause after the line."""
import json, os
T = """
Real Madrid have played six games in Europe this season. They've won all six.|.3
They went to Barcelona, and they won there too. Kylian Mbappé has twenty-five goals in twenty-four games.|.3
And they are losing the league. By eight points.|.45
How can one team be perfect, and in trouble, at the same time? Well, there's one man standing in the middle of it. José Mourinho. He's back.|.35
So let's look at this like a game of chess. Five moves. And in the last one, there's a number that makes this whole season look different. The funny thing is, Mourinho invented that number himself.|.7

Move one. The return.|.3
Last season, Real Madrid won nothing. They started with Xabi Alonso as coach, and sacked him in January. They finished with Álvaro Arbeloa, and he left in May.|.3
Two coaches. No trophies. And Barcelona were champions again.
So in June, thirteen years after he left, Real Madrid called Mourinho. They gave him three years. And they gave him a lot of money.|.3
The biggest signing was Yan Diomande, a winger from Leipzig. With bonuses, that deal could reach a hundred and forty million euros.
They also got Marc Cucurella from Chelsea, and two big names for free. Bernardo Silva, from Manchester City. And Ibrahima Konaté, from Liverpool.|.3
But the best thing Mourinho did cost nothing at all.|.7

Move two. The piece in the wrong place.|.3
Last season, Jude Bellingham played almost everywhere. A bit deeper. A bit wider. Whoever was injured, he filled the hole.
All season, he had thirteen goals and assists put together.|.3
Mourinho took him, and put him back in one spot. Right behind Mbappé. And he told him to stay there.|.35
Look at what happened. He passes the ball less. About forty-three times a game now, instead of fifty-five.
But his shots inside the box went from one point two, to two point one.|.3
And it's Christmas, and he already has nine goals and eight assists. That's more than all of last season.
Somebody asked Bellingham what changed. He said, Mourinho, full stop.|.7

Move three. Attack in Europe.|.3
Inter, two one. Roma away, four three. Leipzig, four one. AEK Athens away, three two. PSV, five one.
Every one of those is a win. But look closely. Three of those five were won by a single goal. They won, but they were wobbling.|.35
This isn't the old Mourinho, who parked the bus and won one nil. This team wants the game to be wild. Because when it's wild, they have the fastest men on the pitch.|.35
And then came the ninth of December. Arsenal away. The champions of England.
Mbappé scores after two minutes. Diomande scores after four. Before half-time, it's four nil.|.3
Mourinho was almost confused. He said they didn't expect Arsenal to leave them so much space.|.3
It finished four two. Real Madrid had never beaten Arsenal in the Champions League before. And they were the first team in the competition to reach the last sixteen.|.7

Move four. Take the king's castle.|.3
The twenty-fifth of October. Barcelona against Real Madrid. Barcelona have played nine league games, and won all nine.
And Real Madrid come without Vinícius. He's banned for four games, after pulling an opponent's hair.|.35
It's one one, with three minutes left. Real win the ball. Bellingham starts the run. Camavinga finds Mbappé. Two one.|.4
It's the only league game Barcelona have lost all season.|.3
And Mourinho still complained. He said the video referee fell asleep in the sixtieth minute.|.35
At that point, Real Madrid looked like they could beat anybody. They won ten games in a row. And then somebody turned up, that nobody was worried about.|.7

Move five. The pawns.|.3
In chess, you don't always lose to the queen. Sometimes you lose to a pawn, that you forgot to look at.|.3
In September, Real lost one nil to Real Betis. Then two one to Atlético.
On the twenty-eighth of November, Alavés came to the Bernabéu. Everyone expected an easy night. Alavés won, two one. Bellingham was sent off for diving.|.3
A week later, in Bilbao, Tchouaméni was sent off after half an hour. One one.|.35
Three defeats and a draw. That's eleven points gone. And not one of them against Barcelona.|.35
Now, the strange part. You'd think the problem is the defence. It isn't. Real Madrid have let in fourteen league goals. Barcelona have let in eighteen.|.3
The problem is at the other end. Real have scored forty-seven. Barcelona have scored seventy-one.|.3
And one Barcelona player, Raphinha, has twenty-four by himself. That's half of everything Real Madrid have scored.|.35
So why does this team score four at Arsenal, and one against Alavés? Here's what I think. Real Madrid love space. Arsenal gave them space. Barcelona gave them space. But a team like Alavés sits deep, and says, okay, you have the ball. Now what?|.35
Then you need patience. You need a clever pass, in a small space. And Real Madrid sold a player who's very good at exactly that. Nico Paz. He's at Como, and he's having the season of his life.|.35
When there's nowhere to run, the fastest team in the world is just a team that's standing still.|.7

Mourinho, of course, has his own explanation. He's gone after the referees so often, that they've been looking into a complaint about him.
He even said, maybe the league was over before it started.|.35
And you can laugh at that. But this is where I have to be fair to him. Because here comes the number.|.45
Real Madrid have forty-three points from eighteen games. There are thirty-eight in a season. If they keep that up, they'll finish with ninety-one.|.3
Ninety-one points. When Barcelona won the league in 2025, they had eighty-eight. So this is a team that would win the league, in a normal year.|.35
But it isn't a normal year. Barcelona have won seventeen out of eighteen. At that speed, they finish with more than a hundred and seven.|.35
And the record in Spain is one hundred. And the first coach who ever got there was José Mourinho. With Real Madrid. In 2012.|.45
So he isn't failing. He's being chased out of his own record book.|.7

So who wins this game? Real have two boards in front of them.
In Spain, they need Barcelona to fall. And there's only one night where they can push them. The ninth of May, at the Bernabéu.|.35
In Europe, they don't need anybody to fall. No table. No Alavés. Just big teams, who want to attack, and leave space behind them.|.35
He's done it before. He won the Champions League with Porto. He won it with Inter. He never won it with Real Madrid. That's the one that's missing.|.35
And if you've watched Mourinho for twenty years, you know which one of those boards he likes.|.6
So here's my question. If you're a Real Madrid fan, and you can only have one. Do you take the league, or the Champions League?
Tell me in the comments. It's your move.
"""
L = []
for x in T.strip().split('\n'):
    if x:
        t, _, g = x.partition('|'); L.append(dict(id=len(L), text=t, gap=round(float(g or .15) * 1.3 + .85, 2)))
json.dump(dict(kokoro_voice='am_puck', kokoro_lang='en-us', kokoro_speed=.88, lines=L), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), ensure_ascii=False, indent=1)
print(len(L), sum(len(l['text'].split()) for l in L))
