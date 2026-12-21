# Agent instructions

This folder is a drawing tool for original 64×64 Factorio-style item icons. It lives in the `factorio-tools` repo. `README.md` is the study log. This file is how to work in it.

You are allowed to add functions, modules, materials, cameras, and drawing strategies. The current code is a starting set, not a closed list. If a silhouette or a material cannot be made with what is here, write the new piece and run it. Try the approach you think will read. The pictures are judged by eye, so a careful wrong guess is more useful than refusing to change the tool.

## How to make an icon

Run `py -3 make.py` from this directory. The interpreter is `py -3`, not `python`. Pillow is already installed.

`save_icon` refuses a file that is not 64×64 RGBA, has a non-transparent outer pixel, or is almost empty (fewer than 200 pixels at alpha 250 or more, or fewer than 80 fully clear pixels). Partial alpha is allowed in the interior. The outer row must be clear, because the game draws an outline from the alpha and a second outline looks wrong. Do not bake a black outline. Do not pack a mip strip. Do not copy a Wube PNG into the repo. Score against the local install when a base-game icon exists, then look at the PNG. Overlap does not know whether an icon reads.

Light comes from the upper left.

Detail smaller than a few final pixels disappears in the Lanczos shrink. Draw large (supersample, usually 4× to 8×) and let the resize soften the edge. A feature that is one source pixel is not a feature.

When the user asks for versions, write new files. Do not overwrite an icon they have already accepted unless they asked for that file to change. Stop emitting rejected names from `jobs()`, and delete the PNGs, or the next run brings them back.

## What has worked

Match the silhouette, the viewing angle, and the number of objects before spending time on the surface.

One normal per face reads as cel shading. `Mesh.smooth` is for curves: cable, capsule, rounded rocks. Do not smooth a surface whose faces should stay different colors. A brick, a crystal facet, and the short plate bevel all got worse when their faces were blended.

The camera decides the object. `half_h` against `thickness` is the difference between "from above," "from the side," and "squashed oval." Factorio plates and bricks are seen from above. A bevel's thickness is part of the silhouette. The original short plate chamfer was preferred to a fatter one.

A brushed metal top is thin concentric rings plus the four-arm shimmer. The rings have to be narrow peaks. A wide band, or a spiral, reads as a thick coil. The four-arm falloff from the first plate version is the one to keep.

Shine is a narrow bright band, the same idea as the glass streak. A broad gradient across the lower half goes dark and muddy. A strong fresnel paints a white halo, which becomes a second outline.

Contact darkening (`ao`) helps where two forms overlap. It does not replace an overlap. Separate rocks with a hard gap read as a diagram. Crystals need a body to grow out of. Loose spikes read as thrown gems.

An etched mark is a thin cut so the surface shading shows through. A filled stamp in a new color looks pasted on. Speckle should be a few pixels wide and only a step away from the base color. Coarse high-contrast noise looks like camouflage. After a texture reads, the usual next note is to quiet it, not to add more.

Circuit boards are front-facing rounded rectangles with a bottom lip. They are not isometric diamonds. Copper traces are about one pixel wide, orthogonal, and broken. If two strokes sit closer than their width, they fuse into a bar. Vias are a few holes at turns, not a circle on every joint. The traces should reach toward the rim. A bright border around the face was the wrong edge. A rim pulled toward the board color, or no separate rim, was preferred. Green is three traces, red is a milder maze, blue is a denser maze.

Glyphs that will be stamped onto a stone or a gas have to stay bold. The same mark is drawn once, on a clear background, and judged before it is composited. Three clear shapes beat a detailed drawing. Hollow shapes (a pine made of bough strokes, a crescent, a wave with a hole in the curl) read better than a filled blob when the user asks for structure.

Gas can be a solid core plus trails at partial alpha. The trails have to taper and curve. A hooked polyline reads as a claw. The core still has to pass the opaque-pixel check.

Several near-copies of one shape are worth keeping when the user says so. Ores and stones in the base game vary a little. Do not delete a set of bases just because one is the weakest.

## Things to avoid

- Do not draw spiral brush lines on plates.
- Do not thicken a bevel until it changes the silhouette. A rolled, multi-ring chamfer did that.
- Do not stand crystal bipyramids upright. They read as flat diamonds. Tilt them, and keep them attached to a body.
- Do not build a sand pile as an ellipsoid. It reads as a rock. Use a bell on a rounded base.
- Do not give stacked glass panes two different sizes.
- Do not use a strong fresnel. It paints a white halo that becomes a second outline.
- Do not leave a gear bore as one flat shade.
- Do not frame a gear so the wheel becomes a squashed oval.
- Do not cover a brick with flecks. They hide the difference between faces.
- Do not show a brick as a tall prism from the side. Look down on it, the way a plate is seen.
- Do not build a plastic bar as a chamfered box. Use a capsule with a highlight that rolls across it.
- Do not paint a rune mark as a filled colored shape on top of the stone. Cut it in.
- Do not draw circuit traces wide enough that neighboring strokes merge.
- Do not put a via on every vertex.
- Do not render obsidian as a pale smooth bar. Keep it dark, faceted, with a narrow streak.
- Do not leave sulfur crystals loose, and do not grow the body until it swallows the spikes.

## Where to start

Flat discs, symbols, pebbles, gas, and glyphs live in the 2D painters (`saw_blade.py`, `originals.py`, `runes.py`). Slabs, coils, wheels, rocks, and crystals go through `engine.py` and `forms.py`. Materials are keys on the dict passed to `render_mesh` (`brushed`, `grain`, `fleck`, `grit`, `pits`, `bump`, `fresnel`, `streak`, `well`, `ao`). A new surface is usually a new key or a new parameter, not a new mesh. A new silhouette is a new mesh or a new painter.

`variants.py` and `runes.py` hold comparison sets. Add to them when the user wants versions. Leave accepted icons in place.
