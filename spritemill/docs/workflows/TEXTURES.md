# Texture development

Use this workflow when the goal is a finish or material family. A machine built to test grain, wear or scale is a demonstration object. A request to deliver that machine as a playable building also needs the [building reviews](BUILDINGS.md). Start with [AGENTS.md](../../AGENTS.md).

## 1. Define the question

Record the family, intended surfaces, scale, motion and existing gaps in a [texture brief](../../briefs/textures/). Check the [catalog](../../textures/index.html) for an existing solution. Research how the real material reflects light, where it wears and which features survive normal zoom. Link sources and document reuse rights for imported assets.

## 2. Build candidates and compare them

Choose a useful range of genuinely different constructions, grain patterns, roughness and relief. Keep a stable ID per candidate and an explicit revision for each visual change. Follow the [library instructions](../../textures/README.md) for builders, map credits and catalog edits.

Render each finish on the same standard comparison assembly using the same light, camera and mapping scale unless scale is the variable under test. Include the same reference finish across separate batches. Inspect the plate, recess, curved boss, pipe and vertical faces. Show names or IDs beside the renders. Also show 64 and 32 pixels per tile so the review can judge game-scale grain before a machine pass. Let the user shortlist candidates and record rejections before investing in a demonstration scene. The industrial plate remains the comparison object. A later sample with a clearer built-in tile scale would make that game-size check easier. Do not replace the plate with a Factorio machine for every finish.

If the industrial plate hides the finish, choose a dedicated sample object before cataloging. Inset stones need a faceted object that shows many faces at once. Settle that object before publishing the catalog samples. When shader values need a human pass, save a Blender file with named controls and walk through those controls before asking for a hand edit.

## 3. Choose the simplest useful demonstration

Reuse an accepted object when possible. Choose broad surfaces for repeat patterns, curved parts for seams and working contacts for wear. If it moves, run [feasibility](../standards/ANIMATION_FEASIBILITY.md) internally. Prefer a simple cycle when the job is to compare textures.

If new geometry is needed, link its brief, show untextured construction first and wait for the user's choice. A separate in-game clay comparison is optional for a disposable texture test. Use it when footprint or scale affects the material decision. A production building still requires that review.

## 4. Review materials in context

Apply the shortlist to identical geometry. Hold camera, lighting, supporting metals and framing constant. Label the dominant finish and any accent materials. Record the parts that use each finish. For mixed studies, remove rejected choices from accents as well as primary surfaces.

Show detailed stills and an in-game comparison at normal zoom and close up. For a standalone swatch with no host, show a sprite-size comparison and record that game appearance remains untested. Follow the [material standard](../standards/MATERIALS.md) to inspect scale, grain direction, roughness, relief and seams. Isolate changes where feasible. Rerender the standard sample and affected demonstration variants after a recipe change.

## 5. Check motion when relevant

Wait for still acceptance. For moving surfaces, use the same phase, camera and timing for every candidate. Track a recognizable grain feature across the loop. Look for sliding grain, flicker and changing highlights at normal speed. A stationary finish study can end with stills.

## 6. Publish the decision

Update the [catalog source](../../textures/catalog.csv) and regenerate the index following the [status and revision rules](../../textures/README.md). Leave unresolved decisions pending. Preserve rejected examples for comparison and exclude them from new builds. Record accepted uses, limits, supporting combinations and evidence in the brief. Follow [review and handoff](../standards/REVIEW_AND_HANDOFF.md).

The [wood study](../../briefs/textures/wood.md) narrowed nine candidates to two. That count describes one review, not a quota.
