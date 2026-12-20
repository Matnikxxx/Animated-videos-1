# How a Car Engine Works — YouTube Short

## Titles
1. How a Car Engine Actually Works (3D Cutaway)
2. 100 Explosions Every Second: Inside Your Car's Engine
3. The 4 Steps That Make Your Car Move

**Recommended:** 100 Explosions Every Second: Inside Your Car's Engine

## Description
At highway speed, a four-cylinder engine fires about a hundred times every second. So what's going on inside?

This 3D cutaway slices open an inline-four petrol engine. It slows one cylinder right down so you can see all four steps: intake, compression, power and exhaust. A live dial shows which step is happening. Then you'll see how the crankshaft turns up-and-down motion into spin, why the cylinders take turns firing, and how that spin reaches the wheels.

#carengine #howitworks #engineering #3danimation #shorts #cars #mechanic #physics #science #automotive

## Hashtags
#carengine #howitworks #engineering #3danimation #shorts #cars #mechanic #physics #science #automotive #education #fourstroke

## Search keywords
how a car engine works, four stroke engine, 4 stroke cycle animation, intake compression power exhaust, how pistons work, crankshaft explained, firing order 1-3-4-2, inline 4 engine, internal combustion engine explained, spark plug, valves and camshaft, car engine 3d animation, engine cutaway

## Final script (narration)
At highway speed, your car's engine makes about a hundred little explosions every second.
Inside are four cylinders. In each one, a piston slides up and down.
Every piston repeats four steps. Step one, intake: the piston drops and sucks in air and fuel.
Step two, compression: the valves close, and the piston squeezes the mix into a tiny space.
Step three, power: the spark plug fires, the fuel burns, and hot gas slams the piston down.
Step four, exhaust: the piston rises and pushes the burnt gas out the exhaust pipe.
Each piston shoves a crankshaft, which turns that up and down motion into spinning.
The four cylinders take turns firing, so the crank gets a push every half turn.
That spin goes through the gearbox to the wheels, and your car moves.
Four simple steps, repeated thousands of times a minute. That's your engine.

## Sources
- [Engine operation (four-stroke cycle) — NASA Glenn Research Center](https://www.grc.nasa.gov/www/K-12/airplane/engopt.html): intake, compression, power and exhaust strokes.
- [Petrol engine — MVW Autotechniek](https://www.mvwautotechniek.nl/en/benzinemotor/): the 1-3-4-2 firing order, half a crank rotation between power strokes.
- [Straight-four engine — Grokipedia](https://grokipedia.com/page/Straight-four_engine): one power stroke per cylinder every two revolutions; a firing event every 180° of crank rotation.
- [Firing order — green-way.com.ua automotive textbook](https://green-way.com.ua/en/dovidniki/pidruchnyk-po-vlashtuvannju-avtomobilja-single/rozdil12-osnovn-tehnichni-harakterystyky-dvyguna/punkt-porjadok-roboty)
- "About a hundred explosions every second" is arithmetic. A four-stroke four-cylinder fires twice per crank revolution. At 3,000 rpm that is 50 revolutions per second, so 100 firings a second. Typical highway cruising is about 2,000–3,000 rpm, which gives about 70–100.

## Production notes
- 3D: Three.js, rendered frame by frame in headless Chromium on the CPU. The engine is a generic inline-four (86 × 86 mm bore and stroke), modelled procedurally with real crank-and-rod motion and cams that drive the valves.
- Simplifications: no valve overlap, and the spark fires at top dead centre. On screen the engine runs much slower than real life so the motion stays readable.
- Environment: Poly Haven `workshop` HDRI and `concrete_floor_worn_001` (both CC0).
- New element: a live four-stroke dial whose needle follows the cut-open cylinder through intake, squeeze, power and exhaust.
- Voice: ElevenLabs "Liam" (premade, free plan) at 1.15x speed. The "Mike" library voice needs a paid ElevenLabs plan through the API.
- Music and SFX: synthesised from scratch in `audio.py`. The engine thumps are timed to every firing shown on screen.
