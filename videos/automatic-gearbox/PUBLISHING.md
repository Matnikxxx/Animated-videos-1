# What Actually Happens Inside an Automatic Gearbox? — YouTube Short

## Titles
1. What Actually Happens Inside an Automatic Gearbox?
2. Your Car's Gears Never Let Go of Each Other
3. How an Automatic Gearbox Changes Gear (3D Cutaway)

**Recommended:** What Actually Happens Inside an Automatic Gearbox?

## Description
Every time an automatic changes gear, two sets of clutches swap places in a fraction of a second. And no gears slide anywhere.

This 3D cutaway opens up the whole gearbox. See how two fans and some oil let you stop at a red light without stalling, how one small gear set can give you a low gear, a direct drive and reverse, and how clutches and tiny oil valves choose which part gets held still.

Narrated with an AI voice (Kokoro, open source).

#cars #howitworks #engineering #automatic #gearbox #3danimation #shorts #transmission #mechanic #education

## Hashtags
#cars #howitworks #engineering #automatic #gearbox #3danimation #shorts #transmission #mechanic #education #torqueconverter #planetarygears

## Search keywords
how does an automatic gearbox work, automatic transmission explained, inside an automatic transmission, torque converter explained, planetary gears explained, how does reverse gear work, lock up clutch, stator torque converter, valve body, 8 speed automatic, automatic vs manual gearbox, car engineering animation

## Final script (narration)
Every time an automatic changes gear, two sets of clutches swap places in a fraction of a second. And you barely feel it.
So what actually happens inside an automatic gearbox?
Start at the engine. In most automatics, it isn't bolted straight to the wheels. It spins a fan, inside a sealed case full of oil.
The oil flies out, and hits a second fan. That one turns the gearbox.
This is the torque converter. It's why you can stop at a red light without stalling. The engine keeps stirring, and the oil just slips past.
When you pull away, a small wheel in the middle bends the oil back, and pushes the first fan even harder. For a moment, you get up to about twice the engine's turning force.
At speed, slipping wastes fuel. So a clutch locks both fans together, and they spin as one.
Now the clever part. The gears.
In a manual, you slide between different pairs of gears. In here, the gears never let go of each other.
There's a sun gear in the middle. Planet gears roll around it. And a ring wraps around them all.
Hold the ring still, and turn the sun. The planets crawl around slowly, with lots of force. That's a low gear.
Lock two parts together, and the whole set spins as one. That's straight through, one to one.
Hold the planets in place instead, and the ring turns backwards. That's reverse.
So changing gear just means choosing which part to hold, and which to let go.
That's the job of these clutches. Stacks of thin plates, sitting in oil. When oil pressure squeezes them, they grip.
Many modern gearboxes link four of these gear sets, with just five clutches and brakes. That's enough for eight speeds.
And the brain is down here. A computer watches your speed and your right foot. Then it opens tiny valves that send oil to the right clutch.
One clutch lets go, just as the next one grabs. The engine never has to stop pushing.
So the next time your car changes gear, remember. Nothing slid into place. Something just got held still.

## Sources
- Torque converter: fluid coupling, the stator, typical torque multiplication of 1.8 to 2.5 to 1, and the lock-up clutch (https://en.wikipedia.org/wiki/Torque_converter, https://auto.howstuffworks.com/torque-converter.htm).
- Four gear sets with five shift elements for eight speeds: ZF (https://www.zf.com/products/en/cars/products_64238.html) and Wikipedia on the ZF 8HP (https://en.wikipedia.org/wiki/ZF_8HP_transmission).
- One shift element opens while another closes: Car and Driver, republished by Yahoo (https://autos.yahoo.com/why-zfs-eight-speed-best-202300828.html).
- "3.5 turns in, 1 turn out" is our own calculation for the gear set shown: with the ring held, the ratio is 1 + ring teeth / sun teeth = 1 + 60 / 24 = 3.5. The teeth in the 3D model really mesh at this ratio.

## Production notes
- 3D: Three.js in headless Chromium. The street, garage, car and gearbox are built in code (`world.js`, `gearbox.js`, `scene.js`). The car and shops are invented. The gearbox is simplified and is not a drawing of one maker's design.
- Colours, glowing oil and the cut-away casing are for clarity. The "3 to 4" shift is an example.
- "In most automatics": some, such as dual-clutch and some hybrid gearboxes, use no torque converter.
- Music and sound effects are synthesised in `audio.py`. No licensed assets.
