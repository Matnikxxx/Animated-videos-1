"""Narration text -> script.json. After "|" is the pause after the line."""
import json, os
T = """
In November, a team from a small city on a lake went to France, to play in the Champions League. They won nine one.|.35
Away from home. Only one other club has ever scored nine in a Champions League game. That was Bayern Munich.|.35
The team is called Como. Seven years ago, somebody bought the whole club for eight hundred and fifty thousand euros. That's about the price of a nice apartment by the water.|.3
And today, they're fourth in the Champions League. The only teams with more points are Real Madrid, Barcelona, and Paris Saint-Germain.|.35
So how does that happen? I'll show you in five postcards. And the last one has a date on it. Because there are two weeks next summer that could break this whole team apart.|.7

Postcard one. The bottom.|.3
Como went bankrupt in 2004. They came back, and in 2016, they went bankrupt again.
In 2017, they started over in the fourth division of Italy. Small grounds. Small crowds. But one thing they always had was the view.|.3
Their stadium sits right on the edge of Lake Como. You can almost kick a ball into the water. Every year, people fly in from all over the world, just to look at that lake.|.3
And in 2019, somebody looked at it, and didn't see a broken football club. They saw the best address in football.|.7

Postcard two. The buyers.|.3
The new owners were the Hartono brothers, from Indonesia. One of the richest families in Asia.
And they didn't start by buying a superstar. They started with an idea. Sell the lake, and the football comes with it.|.3
Come for the weekend. Take the boat. Drink the coffee. Watch the match. Buy the shirt.
And it worked. Before they came, the club sold about ninety thousand euros of shirts and scarves in a year. By 2023, it was almost four million.|.3
In five years, they went from the fourth division to the first. In 2024, Como were back in Serie A, after twenty-one years.|.3
They finished tenth. Then fourth. And that put them in the Champions League, for the first time ever.
On the last day of last season, they won four one, and Milan lost at home. Como finished fourth, with seventy-one points. Milan finished fifth, with seventy.|.4
One point. That's how close this story came to not happening.|.7

Postcard three. The teacher.|.3
In 2022, Cesc Fàbregas came to Como. He'd won the World Cup, and he was thirty-five years old. Everybody thought he was coming for the sunshine.|.3
He bought a small piece of the club, he played one season, and then he became the coach.
And this is what he built. Last season, Como had the ball more than any other team in Italy. About sixty-one percent.|.3
Now, teams like that usually leave the back door open. Como didn't. They let in twenty-nine goals all season. That was the best defence in the league.|.35
So how do they do it? Watch the three midfielders.
They drop back, into one flat line, right in front of their own defence. It looks scared. It looks like they're giving up the middle of the pitch.|.3
It's bait. The other team steps forward to press them. And the moment they step, there's a big hole behind them.
One pass, straight through. And there's a man waiting in that hole. His name is Nico Paz.|.7

Postcard four. The big nights.|.3
September. Their first ever home game in the Champions League. Leipzig come to the lake. Four one to Como.
In October, they lose three two at Feyenoord. Okay, you think. That's the end of the holiday.|.3
One week later, Manchester United arrive. After two minutes, Nico Paz scores. It finishes four one again.|.3
Then France. Lens against Como. A striker called Tasos Douvikas scores three. By the end, six more of his teammates have scored too. Nine one.
It's the biggest away win the Champions League has ever seen.|.35
Then they beat AEK Athens, one nil. And they go to Real Betis, and draw nil nil.
And remember where these games are played. The stadium holds about thirteen thousand people. To get it ready for the Champions League, they had to rebuild one end, and make the pitch wider.|.3
Old Trafford holds seventy-four thousand. It didn't help.|.3
Six games. Thirteen points. Twenty goals scored, and six let in. In their first season.|.35
And Nico Paz? In those six games, he has three goals, and five assists.|.7

Now, before you fall in love with them, let's turn the postcard over. Because there's a price on the back.|.35
This is not a poor little club. Over three seasons, Como have spent about two hundred million euros more on players than they've earned.
One study says the club lost a hundred and five million euros in a single season. The owners just paid it.|.3
So a lot of people in Italy don't call it a fairy tale. They call it a rich man's hobby. And they ask another question. Where are the Italians?
Fàbregas gets asked about that a lot. He says he's tried to buy young Italians, but the best ones choose the bigger clubs.|.35
And I think that's a fair point, on both sides. The money is real. Without it, they're not here.
But look at Manchester United. They're last in the Premier League this Christmas. Look at the clubs who spent more than Como, and would love to swap places with them tonight. Money gets you into the race. It doesn't pick the right players, and it doesn't teach them where to stand.|.7

So, the last postcard. The one with a date on it.|.35
Nico Paz used to belong to Real Madrid. This summer, Como paid sixty million euros to keep him.
But Real Madrid kept a key to the door. Between the first, and the fifteenth of July, they can buy him back, for eighty million.|.35
Two weeks. One email, and a bank transfer. And the best player in the team could be gone.|.3
And it's not only him. Como's own president says it would be unrealistic to expect Fàbregas to stay forever. Every big club in Europe is watching.|.35
So maybe this is how it works for a team like Como. You don't get to keep it. You get to have it, for a while.|.7

But right now, they do have it. They're fifth in Italy, only two points behind Milan. On the nineteenth of December, they went to Milan, and drew one one. Paz scored.|.3
Afterwards, Fàbregas said Como are four or five years ahead of schedule.
And on the twentieth of January, Paris Saint-Germain come to that little stadium, by the lake. About thirteen thousand seats. One of the best teams in the world. And boats going past behind the goal.|.35
Seven years ago, this whole club cost less than some players earn in a week. Now the superstars have to come to them.|.6
So what do you think? Is Como the best story in football? Or is it just the best paid one?
Tell me in the comments. And if you're ever near that lake, send me a postcard.
"""
L = []
for x in T.strip().split('\n'):
    if x:
        t, _, g = x.partition('|'); L.append(dict(id=len(L), text=t, gap=round(float(g or .15) * 1.3 + .85, 2)))
json.dump(dict(kokoro_voice='am_puck', kokoro_lang='en-us', kokoro_speed=.88, lines=L), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), ensure_ascii=False, indent=1)
print(len(L), sum(len(l['text'].split()) for l in L))
