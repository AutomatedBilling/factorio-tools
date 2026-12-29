# Bronze finishes

## 2026-12-29 | Approved after the Bronze Helve miner

The user approved `bronze-fresh`, `bronze-weathered` and `bronze-patina` after the [Bronze Helve miner](../buildings/bronze-helve-miner.md) stills and four-way loop. The catalog status stays Approved. Fresh covers shafts, rollers, fasteners and gear contacts. Weathered covers frames, castings and the pick body. Patina covers ground staples. On that miner, weathered needed a 4x larger hammer scale than the first machine pass, and the staples needed a tighter patina scale so a green island could land. The [catalog](../../textures/index.html#bronze-fresh) holds the approved assembly samples. Factorio placement of the bronze miner remains untested.

## 2026-12-29 | All three bronze finishes approved

The user approved `bronze-fresh`, weathered V2 and patina V2. Fresh stays unchanged. Weathered V2 lifts the dirty dark oxide, lets lighter brown bronze show through, and enlarges the normal-map hammer marks by 80%. Patina V2 keeps an aged orange-brown body and confines the green oxidation to smaller islands covering about a tenth of the surface. V1 weathered and patina renders stay in `.preview/bronze/v1/`. The [catalog](../../textures/index.html#bronze-fresh) holds the approved samples. In-game appearance is untested.

## 2026-12-29 | First comparison notes

The three finishes stay distinct on the standard assembly. Fresh reads as warm hammered metal. Weathered keeps the dark brown body and sparse green flecks from the axe photograph. Patina keeps green-blue crust, orange cuprite islands and pits. At 64 pixels per tile the three hues remain separate. At 32 pixels the hammer facets collapse and the finishes read mainly as gold, dark brown and green. Polished contact edges are still a later treatment. In-game appearance is untested. Decisions are pending.

## 2026-12-29 | First comparison

Three bronze finishes on the standard comparison assembly. Decisions are pending. The catalog has iron, steel and a rejected raised-copper swatch. It has no bronze family.

Candidates: `bronze-fresh`, `bronze-weathered`, `bronze-patina`.

- **Fresh** follows the polished replica axe. Warm golden-brown metal, shallow hammer facets and a smoother, brighter body. The cutting edge in the reference is a contact polish on that tool. This pass keeps the finish as a whole-surface material.
- **Weathered** follows the Swedish Bronze Age axes. Dark brown-black oxide, hammer marks still readable, and only sparse green flecks.
- **Patina** follows the corroded spoon, blade and hook. Thick green-blue burial crust, orange-brown cuprite islands, pale deposits and pitting. The hammer relief is mostly buried.

All three share one original hammered height field. Small overlapping divots stand in for hand-worked bronze. The maps are procedural. The reference photographs are study images only.

The industrial plate, recess, boss, pipe and vertical faces are the comparison object. Drafts stay under `.preview/bronze/`. In-game appearance is untested.

From the SpriteMill root, one Blender job at a time:

```
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/generate_bronze.py
py -3 textures/studies/bronze_maps.py
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/studies/bronze_review.py
py -3 textures/studies/bronze_sheet.py
```

## Real-world references

### Sources
- [Getty, Bronze Patinas, Noble and Vile](https://www.getty.edu/news/bronze-patinas-noble-and-vile/) - Burial bronzes run from red-brown cuprite through green malachite and blue azurite. The surviving color records the burial, more than the original polish.
- [Artistic and Laboratory Patinas on Copper and Bronze](https://www.mdpi.com/2076-3417/13/21/11873) - A thin reddish-brown oxide comes first. Longer exposure darkens the surface. Green copper salts appear later.
- [Copper and Bronze in Art](https://www.academia.edu/122745868/Copper_and_Bronze_in_Art_Corrosion_Colorants_Conservation) - Cuprite is the common red-brown copper oxide. Tenorite is a dull black oxide. Green corrosion is a later copper salt, often called verdigris in ordinary speech.
- [Bronze vs copper vs brass](https://madegooddesigns.com/bronze-vs-copper-vs-brass/) - Fresh bronze sits between copper and brass: browner than brass, less red than copper. A common swatch is about `#CD7F32`.
- Study photographs supplied with the request, stored as [fresh axe](references/bronze-fresh-axe.jpg), [weathered axes](references/bronze-weathered-axes.jpg) and [patinated tools](references/bronze-patina-tools.jpg).

### Design observations
- Fresh bronze is a warm metal. Broad sky reflections and hammer facets have to carry the polish. A flat yellow fill reads as paint.
- Weathered bronze in the axe photograph is dark and still metallic in the recesses. The green is a small accent at worn corners.
- Heavy patina is mostly dielectric crust. Remaining metal shows as orange-brown islands. White bloom and pits break the green.
- Hammer marks on the replica are small overlapping facets. At 32 pixels per tile those facets have to stay coarse enough to survive reduction.
- Copper oxidation is green because bronze is mostly copper. Iron rust is the wrong corrosion color for this family.

### Opportunities
- After a shortlist, a host with a working edge can test polished contact wear separately from the body finish.
- Cast bronze fittings, bushings and statue-like housings are plausible later uses.

## Request

> I'd like to make another material using the SpriteMill new texture workflow. this material is going to be bronze, and let's do maybe three different types of bronze. So one that is like a smooth, refined fresh, or something like a polished edge worn bronze. and then one middle tier where it's like slightly weathered, and then one heavily weathered, heavily like let me see, like tinted, there's another word. I guess in effect we'll be using a type of... hold on. Yeah, using a type of normal map to make like very small scale, but rough divots in the material, so it looks like it's been like hand hammered into place. And, yeah, I think that should be enough to go off of. How does this sound? Any I guess I gave you three reference images to go off of. the first one is kind of a middleware. the second one is heavyware. The third one is fresh, smooth. and I guess an interesting note for bronze that I learned from these images is that oxidation on bronze is actually green, which I guess makes sense from the amount of copper in it. but yeah, go ahead and use these reference images and see if we can make some nice textures that follow this pattern.
