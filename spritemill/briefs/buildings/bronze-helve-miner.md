# Bronze Helve miner

## 2026-12-29 | Animation accepted

The user accepted the four-way bronze loop. [Full render](../../examples/machines/bronze-helve-miner-four-way.gif) · [Game 1×](../../examples/machines/bronze-helve-miner-four-way-1x.gif). Iron Helve miner V1 stays the playable baseline. The bronze copy remains a finish study. Factorio placement is untested.

> This turned out excellent, I think. So, upgrade the all three textures we made here to approved on the mod, and let's proceed with other wrap-up procedures.

## 2026-12-29 | First bronze still

This is a finish study on the approved [Helve miner V1](helve-miner.md) geometry. The iron V1 stays the baseline. The bronze copy reuses that construction, camera, lighting and leather bands, and replaces the iron and steel surfaces with the approved bronze family.

- Weathered bronze covers the frame, castings, arm and pick body.
- Patinated bronze covers the ground staples.
- Fresh bronze covers shafts, rollers, fasteners, the spring and the bevels.
- The pick keeps polished bronze edges in place of the iron edge wear.
- Leather bindings stay Deep Pebble L2.
- Hammer maps use a 2.4 host scale so the approved divots stay small on the framed miner. Ground staples use a 3.2 patina scale so the thin wire can pick up a green island.

## 2026-12-29 | Larger weathered scale and contact polish

Weathered bronze is 4x larger than the first still. Gear contact faces and the spring stay fresh bronze. The lifting-cam track is smooth polished bronze.

> This is a good v1. I can tell immediately that the Bronze weathered material needs a much larger scale when being displayed in game. I would say let's try and do four X on that scale, increased by 300%. And then reshow me the test renders. Additionally the contact points between the two gears should be using the fresh bronze, as well as the spring, as well as the contact point on the the part of the wheel that's driving the spring down. there's an oddly shaped wheel gear thing there. the outer circumference of that should have a smooth polished bronze material to it. And let's see how that look. I like the weather pattern, the weathering pattern you put in some of these places.

## 2026-12-29 | Four-way animation draft

Still 02 is accepted for motion. The bronze copy uses the same V1 timing, four facings, shadows and 40-frame loop. Drafts stay under `.preview/bronze-helve-miner/`. Iron V1 output and the preview mod are unchanged. In-game placement waits for animation review.

> That looks really good. Could you go ahead and animate this with these pictures?

From the SpriteMill root:

```
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P buildings/miners/bronze_helve_miner.py
py -3 -m buildings.miners.bronze_helve_review
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P buildings/miners/bronze_helve_miner.py -- animate
py -3 -m buildings.miners.bronze_helve_animation
```

## Request

> Yeah, all of these are excellent. do you think you could make an attempt at re visiting the texture on our Helve Minor V1? I'd like you to test using these new bronze textures over the iron that that was originally made with. do this in a way that it's, you know, we can revert it, or maybe like make a, a fresh copy of the Helve Minor, and call it the Bronze Helve Minor or something. I think that'll work best. does that sound good to you?
