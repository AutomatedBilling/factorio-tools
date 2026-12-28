# Vehicles

**Placeholder.** No general vehicle workflow has been adopted. Follow [AGENTS.md](../../AGENTS.md), the [sprite contract](../standards/FACTORIO_SPRITE_SPEC.md) and the current [vehicle brief](../../briefs/vehicles/forest-crawler.md). Keep vehicle-specific assumptions out of other workflows.

A future workflow should address direction counts, rotation, locomotion, independent assemblies, terrain interaction, sprite layers and game behavior. The [Crawler commands](../../README.md) describe one implementation.

Forest Crawler's art notes are outside this repository. Consult them when available if the subject is that vehicle:

- [visual-design.md](../../../../mods/forest-crawler/docs/visual-design.md)
- [picture-options.md](../../../../mods/forest-crawler/docs/picture-options.md)

Start from the brief and the calibrated rig. Keep the existing Crawler body sheet intact.

## Combining finished assets

Treat an assembly as a new proportion check even when every part has passed separately. Inspect a static grayscale side, front and obstructed diagonal at gameplay size before rendering all headings. Compare with a vanilla vehicle on the same track.

Parts that must stay fixed together should share a body transform. Reserve independent layers for real relative motion. Test a small set of headings on a moving straight, coupled turn and reversing curve before the full batch. Watch the contact points, then check the lights at night. The [Gromit handcar](../../briefs/vehicles/gromit-engine.md) showed why a still frame can miss drift.
