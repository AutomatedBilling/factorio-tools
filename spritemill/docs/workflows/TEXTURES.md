# Texture development

Use this workflow when the goal is a finish or material family. A machine built to test grain, wear or scale is a demonstration object. A request to deliver that machine as a playable building also needs the [building reviews](BUILDINGS.md). Start with [AGENTS.md](../../AGENTS.md).

## 1. Define the question

Use the [finish library](../../textures/index.html) as a visual dictionary. Identify the closest base material and any separate effects. Give candidates descriptive adjective–noun names from the first review, such as Spangled Galvanized Steel. Use visible effect names such as Seam Oxidation. Reserve codes for internal IDs and store versions separately.

Record the family, intended surfaces, scale, motion and existing gaps in a [texture brief](../../briefs/textures/). Check the [catalog](../../textures/index.html) for an existing solution. Research how the real material reflects light, where it wears and which features survive normal zoom. Link sources and document reuse rights for imported assets.

## 2. Build candidates and compare them

Calibrate feature size against [Raised Diamond Tread](../../textures/index.html#fine-tread) and [Hammered Dimples](../../textures/index.html#fine-dimples). Start fine. Compare against the untreated base at 1× for changes in sheen, roughness and perceived scale. Use 3× and the detail render to diagnose repetition or seams. Avoid enlarging marks just to make them countable.

For industrial weathering, start with muted earthy colors, dark recesses, restrained highlights and irregular transitions. Concentrate brighter accents where the reference supports them. Compare [Muted Pitted Rust](../../textures/index.html#heavy-muted-rust) for exposed working steel and [Heavily Rusted Rebar](../../textures/index.html#rusted-rebar) for dirt-covered hardware. Check for excessive red, orange and near-white highlights before the first review.

Choose a useful range of genuinely different constructions, grain patterns, roughness and relief. Keep a stable ID per candidate and an explicit revision for each visual change. Follow the [library instructions](../../textures/README.md) for builders, map credits and catalog edits.

Use the [Material Test Box](../../briefs/textures/reference-gearbox.md) for all texture comparisons except gems. Use the [icosphere assembly](../../textures/studies/gem_review.py) for gem previews and game comparisons. Follow the [library commands](../../textures/README.md) to show detailed Blender renders and actual Factorio screenshots at 1× and 3× with the vanilla burner mining drill on the left. Keep the same order and label the finish IDs. Include a common finish across batches. Hold geometry, light, camera and mapping scale fixed unless scale is the variable under test. Inspect the lid, recessed spur wheel, shaft, bolts and vertical faces. Let the user shortlist candidates before building additional scenes.

For gems, check facet contrast across the sphere and both smaller stones. When shader values need a human pass, save a Blender file with named controls and walk through those controls before asking for a hand edit.

## 3. Choose the simplest useful demonstration

Reuse an accepted object when possible. Choose broad surfaces for repeat patterns, curved parts for seams and working contacts for wear. If it moves, run [feasibility](../standards/ANIMATION_FEASIBILITY.md) internally. Prefer a simple cycle when the job is to compare textures.

If new geometry is needed, link its brief, show untextured construction first and wait for the user's choice. A separate in-game clay comparison is optional for a disposable texture test. Use it when footprint or scale affects the material decision. A production building still requires that review.

## 4. Review materials in context

For mixed-material studies, map each visible part to a base material and any effects before rendering. Consult placement notes. Prefer approved geometry to isolate the palette. Compare the complete machine beside vanilla equipment at 1× and 3×. Check whether adjacent finishes compete, weathering overwhelms small parts, and the working mechanism remains easy to follow. Inspect contacts for shared wear, such as [Ground Oxidation around anchors](../../examples/index.html#ground-oxidation). Record successful pairings and limitations in the brief.

Apply the shortlist to identical geometry. Hold camera, lighting, supporting metals and framing constant. Label the dominant finish and any accent materials. Record the parts that use each finish. For mixed studies, remove rejected choices from accents as well as primary surfaces.

Show detailed stills and the in-game comparison even for standalone finishes. Follow the [material standard](../standards/MATERIALS.md) to inspect scale, grain direction, roughness, relief and seams. Isolate changes where feasible. Rerender the standard sample and affected demonstration variants after a recipe change.

## 5. Check motion when relevant

Wait for still acceptance. For moving surfaces, use the same phase, camera and timing for every candidate. Track a recognizable grain feature across the loop. Look for sliding grain, flicker and changing highlights at normal speed. A stationary finish study can end with stills.

## 6. Publish the decision

Keep developing forward. When a host exposes a weakness in an older finish, check placement and mapping first. If the recipe needs work, compare its successor alongside the original on identical geometry. Preserve the existing approval during review. After approval, retire the older entry only when superseded and record its replacement under the library revision rules.

Assign one candidate to every visible Test Box part in both the detailed and game renders. Compare the lid and walls with the teeth, shaft, bolts and braces at 1× and 3×. Preserve the effect's natural contact or exposure masks. Never omit awkward parts to improve a preview.

Write one sentence in the existing CSV notes stating where the finish reads best and any observed limitations. Do this during review without requesting separate votes. Preserve user constraints and distinguish a recommendation from explicit approval. If a size was not tested, say so. Keep a single status. For actual machines, use the notes to choose parts and verify the result on the host.

Update the [catalog source](../../textures/catalog.csv) and regenerate the index following the [status and revision rules](../../textures/README.md). Leave unresolved decisions pending. Preserve rejected examples for comparison and exclude them from new builds. Record accepted uses, limits, supporting combinations and evidence in the brief. Follow [review and handoff](../standards/REVIEW_AND_HANDOFF.md).

The [wood study](../../briefs/textures/wood.md) narrowed nine candidates to two. That count describes one review, not a quota.
