# Gem finishes

## 2026-12-29 | Retrospective

The user was happy with the six painted finishes. The long revision path came from treating the gems as a basic glass material, then needing a Blender hand edit of Facet Colors. The named-control walkthrough made that edit possible. The clay brooch was a bland host. The icosphere sample is accepted. Other inset hosts or base materials remain open. In-game appearance remains untested.

## 2026-12-29 | Icosphere sample

The user approved the icosphere sample object. Catalog stills now use a large icosphere, a companion brilliant and a hexagonal crystal. The side stones sit slightly in front and cover a little of the sphere. The sample camera is 42 degrees. Rebuild with `textures/studies/gem_review.py`. The earlier brilliant assembly remains available with `-- brilliant`.

## 2026-12-29 | Approved painted gems

The user approved the painted emerald, ruby, sapphire, citrine, topaz and amethyst finishes. They are cataloged as `gem-emerald`, `gem-ruby`, `gem-sapphire`, `gem-citrine`, `gem-topaz` and `gem-amethyst`. Use them as inset flavor on a larger host. The [catalog](../../textures/index.html#gem-sapphire) holds the samples. The [study page](../../docs/studies/gems/index.html) keeps the comparison sheet, sprite-size crops and clay brooch. Rebuild with `textures/gems.py` and `textures/studies/gem_review.py`. In-game appearance remains untested.

## 2026-12-29 | Shared painted colors

The user retuned sapphire **Facet Colors** and asked for the other established colors with those settings. Emerald, ruby, citrine, topaz and amethyst now use the same ramp positions, Map Range, rim, and shine. Each species keeps the sapphire values and shifts hue.

## 2026-12-29 | Denser sapphire facets

The user kept the painted sapphire and asked for more blue steps on **Facet Colors**. The dark end and the pale end stay narrow. The middle of the ramp now holds a longer run of mid blues. The reflectivity node stays the anisotropic shader from the hand edit.

## 2026-12-29 | Painted sapphire

The opaque revision still read as pale plastic shards. The user asked for more research and a sapphire-only rebuild. The new sapphire is a painted cut stone: each facet takes one flat tone from a constant ramp, the rim stays navy, and a hard glint sits on the lit edges. The palette follows the pixel sapphire reference. Other species later reused that painted shader.

Approved samples: `textures/renders/gem-sapphire.png` and the other five catalog stills. Seated still: `docs/studies/gems/brooch-sapphire.png`.

## 2026-12-29 | Opaque revision

The first glassy studies were too transparent for game use. The user asked for mostly opaque stones that still read as gems at a glance. Color should come from facet contrast, not from seeing the host through the table.

Study references, not reusable textures:
- [Pixel sapphire](references/sapphire-pixel.png) - navy rim, mid-blue faces, hard white highlights.
- [Rough sapphire](references/sapphire-rough.jpg) - saturated blue body with bright facet chips.
- [Inset stones](references/inset-gems-gauntlet.jpg) - gems as small flavor on a larger object.

The current host is a [clay brooch](../doodads/gem-brooch.md) with five seated sapphires. The plaque stays clay so the stones remain the only saturated color.

## 2026-12-29 | First comparison

Six colored stones share one glassy shader and one faceted comparison object. Color, absorption density and refractive index change by species. Diamond is out of this pass. Decisions are pending.

Candidates: `gem-emerald`, `gem-ruby`, `gem-sapphire`, `gem-citrine`, `gem-topaz`, `gem-amethyst`.

The industrial plate, recess, boss and pipe hide transmission and facet fire. The approved sample uses a large icosphere, a smaller companion brilliant and a hexagonal crystal. Cycles carries the refraction. EEVEE is the usual library engine and is a poor match for internal reflections.

At 64 pixels the six hues stay distinct. At 32 pixels the stones keep their color, while most facet flashes collapse to one or two highlights. Ruby is the darkest of the set. Citrine is the palest. In-game appearance is untested.

Drafts stay under `.preview/gems/`. Approved samples live in the catalog and [gem study](../../docs/studies/gems/index.html).

From the SpriteMill root, one Blender job at a time:

```
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/studies/gem_review.py -- gem-emerald gem-ruby gem-sapphire gem-citrine gem-topaz gem-amethyst
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P doodads/gem_brooch.py
py -3 textures/studies/gem_sheet.py
```

Open [the gem study](../../docs/studies/gems/index.html) or the [catalog](../../textures/index.html#gem-sapphire) in Chrome.

## Real-world references

### Sources
- [International Gem Society refractive index table](https://www.gemsociety.org/article/table-refractive-index-double-refraction-gems/) - Species IOR ranges used for the glass shader.
- [GemSelect dispersion chart](https://www.gemselect.com/gem-info/dispersion-chart.php) - Fire is modest on these six stones compared with diamond. Facet contrast has to carry the shimmer.
- [GemSelect gems by color](https://www.gemselect.com/gem-info/gems-by-color.php) - Emerald green, ruby red, sapphire blue, citrine yellow, imperial topaz orange, amethyst purple.
- [Blender Stack Exchange gem shader](https://blender.stackexchange.com/questions/238188/how-do-i-create-a-gem-shader-by-mixing-shaders-together) - White transmission surface plus volume absorption for body color.

### Design observations
- Ruby and sapphire are both corundum, IOR about 1.77. Emerald is beryl near 1.58. Topaz sits near 1.62. Citrine and amethyst are quartz near 1.55.
- Body color comes from light traveling through the stone. Thicker paths go darker. A flat tinted plastic highlight will not read as a gem.
- A round brilliant gives a table, crown facets and pavilion flashes. A hexagonal prism shows the raw crystal habit of beryl and quartz.
- At Factorio size the stone has to keep a clear hue and a few bright facet hits. Fine jardin and spectral fire will disappear first.

### Opportunities
- After the stills, a host object such as a socket, ring or enchanting focus can test the finish at 32 and 64 pixels per tile.
- Tiger's eye was considered for orange and set aside. It is chatoyant and fibrous, not a glassy faceted stone.

## Request

> in the factorial tools sprite mill folder, I want to do the workflow for creating some new textures. And let's get maybe a little spelly here. I want to do a couple of like gemstone or gem textures. so we might need to modify thethe default render. Test object to better suit something that's like. Kind of glassy or You know, something where we want to have facets and faces for the light to reflect off of. to give this a kind of an interesting shimmer. So I want you to draw up some. Like gemstone textures we can use and let's, let's see, we should do emerald, ruby, sapphire. The yellow one, I think it's like citrone. So that's yellow, green, blue, red. We may as well do an orange one that's like tiger stone or tiger's eye or something. Or topaz maybe. I think topaz is the right one. I don't think we should do diamond for now just because it would look really basic. just to be like white. And what would be. I guess we're missing a purple one. Purple would be like amethyst. So figure out how many that was and make a few examples for me to review. we can probably use a similar, like, material in Blender for each and just vary the color. so it might be pretty straightforward to get a bunch that are similar like this.
