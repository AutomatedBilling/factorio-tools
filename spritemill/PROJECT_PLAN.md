# Spritemill design handoff

## Current state

The static pipeline works. Scripted Blender models produce separate color and shadow sprites, a thumbnail, and a Lua module with the shifts and sizes. The local preview mod places selected entities for review. It is not included in this repo. See [README](README.md) for commands and [GROK.md](GROK.md) for the user's art feedback and approval steps.

**Awaiting motion review:** [Burner mining drill](briefs/burner-mining-drill.md). The user accepted the static Auger with the narrower chute and separate wear plate. Preserve it as the idle sprite. `auger` is the original blockout, `auger-static` is the approved idle, and `auger-working` builds a separate south-facing cycle. [Review the loop](README.md#burner-mining-drill-previews) with `/spritemill-auger` in a test save. Other facings and designs are out of scope for this POC.

## What the names mean

- **Calibration:** `crate` is the 1×1 iron crate; `furnace` is the 3×3 dark furnace compared with electric. Both are placement references, not style templates.
- **Stone, 2×2:** `sheet` shows Kiln, Dome and Hearth. Keep Dome's tapered stone silhouette, recessed mouth and open chimney as a reference. Hearth should read as curved courses of separate bricks. `stone` is the rejected boxy Cobble model, not the review row. Cairn and Arch are discarded. Keep their files for history.
- **Steel, 2×2:** the [initial brief](briefs/steel-furnace.md) produced Ducts, Drum and Crown. **Drum was the direction to keep**, with material separation the next concern. The later `steel-sheet` and local mod row show **Bands, Jacket and Pipes**. These are studies of the drum, not three new approvals.
- **Snapshots only:** `band-furnace` (singular), `hoop-furnace` and `shell-furnace` have saved outputs but no builders here. Do not confuse Band with the renderable `bands`.

## Before continuing a design

Use `--draft` first. Compare at game zoom for silhouette, material separation, believable working parts, ground contact and a hard rightward shadow. The rig aligns the last visible row to a measured reference; it cannot decide whether a full-width base crosses the walk line. Verify that in Factorio.

The steel models are blockouts. In `steel.py`, `add_mouth` places a dark block and fire in front of the body, and `add_stack` places a dark cylinder on the cap. Neither cuts a cavity. For a finished design, check the recess, chimney depth and whether the ducts actually connect before adding surface detail. Keep the fire separate for later animation.

**Known baseline difference:** the saved iron crate shadow is 121×42 with shift `(15.75, 9)`. Reprocessing the archived passes, even with the pre-cleanup script, yields 118×40 at `(15.50, 9)`. Preserve the saved bundle until the difference is reviewed. The other 13 renderable bundles matched their archived passes at handoff.

## Later, not current work

Animation needs an accepted static design first. Turntables (16 facings, then 64) and a Forest Crawler body are future milestones, not implemented features. This remains a local tool, not a public mod pack. External mesh generators and paid services require explicit user approval.
