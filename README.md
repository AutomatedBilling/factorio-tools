# Factorio tools

One public git monorepo for local Factorio helpers: [AutomatedBilling/factorio-tools](https://github.com/AutomatedBilling/factorio-tools). Each tool lives in its own folder. New tools go here instead of getting a separate repo.

These tools are AI-first. An agent is expected to add the programs, subjects, and checks a new asset needs. Do not stop at a one-off picture, and do not hand-edit the output.

## Tools

- [Spritemill](./spritemill/README.md) ([examples](./spritemill/examples/README.md)) — scripted Blender models, reusable mechanisms, static sprites and an animated burner drill proof of concept. Start with the [design handoff](./spritemill/PROJECT_PLAN.md) and [art direction](./spritemill/AGENTS.md).
- [Iconographer](./iconographer/README.md) — original 64×64 item icons.
- [Atlas](./atlas/README.md) — browser for Factorio items, buildings and technologies. Rebuilding requires a local game data dump.

Run each tool from its own folder. For a read-only Spritemill check, run `py -3 check.py` from `spritemill/`. Blender and Factorio are not needed for that check. See each tool's README for prerequisites and commands.
