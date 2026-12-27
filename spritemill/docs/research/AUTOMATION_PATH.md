# Automation path

Historical background. See the [current handoff](../../PROJECT_PLAN.md) for decisions and [README](../../README.md) for working commands.

Can AI fully automate Factorio art from a text brief to a placed sprite? Most of the machine, yes. The last look, not yet.

This is an AI-first project. The agent owns the programs, not just the latest picture. When a brief needs a new model, a new subject, a new check, or a new way to place the result, write that program and run it. Do not hand-edit the PNG. Do not treat the crate and furnace scripts as the whole tool.

## What xQc actually automated

In December 2026 xQc used agent swarms to make 3D models for Roblox and Unreal. Those engines load meshes. Factorio loads 2D sheets. His pipeline stops at the point where this project starts.

The parts worth copying:

- Generate several candidates and judge them in the actual game.
- Write style rules before asking for a pile of models.
- Demand visible checkpoints: show the finished sprite, not a status line.
- Cap local Blender and game instances. His PC died from too many concurrent renders and Studio copies.
- Keep version control once more than one agent writes files.

## What Wube still does by hand

Even with a mature pipeline, Wube's Friday Facts describe:

- concept sketches and a meeting about layers, color, and mood
- Blender models built to be re-rendered
- Photoshop masks that push contrast and edges
- After Effects compositing for large animation sets
- an in-game look, then a return to Blender

The automatable core is already there: one-button re-render, crop, sheet pack, generated Lua. The remaining human work is taste and the last contrast pass.

## Split of labor

**An agent can own these steps**

- Build a Factorio camera, sun, and shadow catcher in Blender from a script.
- Import or construct a model, set scale, and sit it on the ground plane.
- Render color and shadow as separate files.
- Rotate a model through 16 or 64 facings.
- Pack frames onto a sheet, crop empty margin, and write a Lua snippet.
- Refuse a PNG that fails the spec.
- Re-run the whole path after a model change.

**An agent can partly own these steps**

- Hard-surface machines built from boxes, cylinders, bevels, and scripted `bpy` geometry. This is the better first source for Factorio buildings.
- AI mesh generators for rocks, wrecks, plants, and other organic props.
- Contrast and edge cleanup that imitates Wube's Photoshop masks.
- Choosing among several generated models.

**A person still has to look**

- Does this read as Factorio at normal zoom, next to a chest and a spidertron?
- Is the silhouette bold enough that fine greebles have not turned to mud?
- Do the feet, sockets, or shadow sit on the tile the prototype claims?

A vision model can help with that review. It does not replace placing the sprite in the game.

## Why 3D-to-2D is the easier half

Once a model exists, rendering it is a fixed camera, a fixed light, and a script. That is ordinary software. The hard part is making the model, lighting, and silhouette belong next to Wube art.

AI 3D tools are strongest at props and characters for 3D games. Factorio machines are hard-surface, slightly cheated, and read from one camera. A scripted Blender model of a crate or a tank hull is more likely to survive that camera than a photoreal mesh from a general 3D generator.

So the order is:

1. Lock the render rig on an original crate.
2. Place that crate in Factorio.
3. Only then try other model sources, including AI generators.
4. Blind-test those generators in-game.

## Recommended first proof

A static original crate:

- one color PNG
- one shadow PNG
- `scale = 0.5`
- a tiny test mod or a `/c` spawn that places it beside a wooden chest

If that crate looks pasted on, the rig is wrong. If it sits on the same ground as the chest, the machine is real, and model quality becomes the next problem.

Do not start with Forest Crawler. That body needs 64 facings, a hip ring, sockets that match `mount_position`, and a saw that stays on the same side of the cabin in every frame.

## Paid tools

Tripo, Meshy, Rodin, Hunyuan, and similar services can emit meshes. None of them emit Factorio sprite sheets. Using one is a later experiment, and it needs an account the user chooses. This documentation pass does not sign up for any of them.

Local Blender is already installed. That is enough to prove the conversion path.

## Honest answer

Fully automatic Factorio art, with no human look, is not the near-term target. Fully automatic conversion from a finished 3D model to a Factorio sprite sheet is a realistic target. Fully automatic modeling is useful for drafts and for organic props, and it still needs the same in-game judgment xQc used on his crates.
