# Review and handoff

[Agent instructions](../../AGENTS.md) determine the workflow. The chosen workflow sets the review milestones.

## Prepare the brief

For **every new doodad, building or vehicle**, save a Markdown brief in the applicable [brief category](../../AGENTS.md#choose-a-workflow) using a descriptive filename before modeling. Show it for review. Keep the original request as a record and put dated decisions above it as the design evolves. Link the brief from the handoff. Keep rejected studies clearly labeled so a future agent can learn from them.

### Reference research

Before drafting a brief for a new machine, building, vehicle or mechanical doodad, research real equipment that does the same job. Scale the search to the complexity of the design. Research is part of preparing the brief and needs no separate approval.

- Look through manufacturer catalogs, engineering references, technical drawings and photographs of modern or historical machinery.
- Learn the names of the mechanism and its parts. Prefer authoritative technical sources when checking how the parts move, connect and transmit power.
- Compare silhouettes, proportions and construction details. Look for an arrangement or variation the initial request might have overlooked.
- Bring useful discoveries to the brief review. Explain which details you would preserve, adapt or simplify for an original sprite. Treat reference images as study material unless their license explicitly permits reuse.

Include this section in each new brief. Keep the findings in the brief itself and link directly to the useful sources so the next agent can revisit them.

```markdown
## Real-world references

### Sources
- [Source name](URL) - What this reference helped establish.

### Design observations
- Describe the relevant construction, characteristic shapes and proportions, and mechanical principles worth preserving.

### Opportunities
- Suggest a variation or detail worth exploring and explain how it could improve this design.
```

For finish studies, record the material family, comparison object, candidate IDs and decisions in [texture briefs](../../briefs/textures/). For moving designs run the [automatic assessment](ANIMATION_FEASIBILITY.md) during the brief.

## Present the work

Use Chrome for local reviews on this workstation. When a design reaches a useful milestone, preserve a representative original render and any lasting review page in the matching [examples category](../../examples/README.md). Keep drafts under `.preview/`. Check that gallery links work from a fresh checkout.

When you show a doodad or building for review, include a short parts list. Name each visible piece the user might mention, and say in one line where it sits and what it does. Use those names in later notes. Update the list if a revision adds, removes, or renames a part.

## Saving a final doodad or building

Treat natural approval such as "this is the final version", "let's finalize this", or "looks good, save it" as a request to archive the finished item. No special phrase or second confirmation is needed. Approval of an intermediate study or a request for further changes alone does not finalize the item.

1. Save the approved full-resolution GIF showing one complete operating cycle in `examples/doodads/` for a doodad or `examples/machines/` for a building. Copy the approved original when available. If only the finished animation exists, render its GIF first. If motion is unfinished, record what remains and keep the still labeled as a study.
2. Embed the GIF in the matching section of [examples/index.html](../../examples/index.html) with a descriptive title, alt text and a link to the GIF. Update [examples/README.md](../../examples/README.md) at the same time. Use stable relative paths and update an existing entry for the same design.
3. Verify the saved GIF animates, matches the approved render and opens from the gallery offline. Record the accepted version in the brief and handoff. Complete the save before the retrospective.

For buildings, reconcile the approved views with the [rotation and placement checks](../workflows/BUILDINGS.md#7-final-in-game-playtest-for-buildings). Record which directions the game logic requires, which were visually reviewed and which were tested for function. Preserve any per-facing placement settings with the sheets. Verify that the gallery reflects the last in-game adjustments, including shifts made only in Lua. Label a finish-only study clearly when placement or gameplay remains untested.

## Wrap-up and handoff

When the user is ready to close a project, proof of concept or milestone, hold a short retrospective before handing it off. Do this even if the work stops at a static design. Cover both the result and how we worked together.

Ask these three questions one at a time, in order. Give the user room to answer before moving on. If the user leads the discussion, follow their lead and don't repeat questions they've already answered. Contribute your own candid observations, using specific decisions, renders, tests or in-game feedback as evidence.

1. **What went well?** Identify what made the result work and what made collaboration easier. Name the decisions, tools or review steps worth repeating and explain why they helped.
2. **What didn't go well?** Pinpoint where the result fell short, a misunderstanding caused rework, or a problem surfaced later than it should have. Describe the impact and distinguish what we observed from what we suspect caused it.
3. **What could be improved?** Turn the most important lessons into concrete changes for the next project. Say when to apply each change and how the next agent could tell whether it helped.

Close by summarizing what to keep, what to change and what remains open. Let the user correct the summary. Record agreed, reusable lessons in the relevant workflow or standard and project-specific decisions, limitations and next steps in [PROJECT_PLAN.md](../../PROJECT_PLAN.md). Identify materials, parts, assemblies and checks worth carrying forward. Name a plausible second use before generalizing a one-off detail. A suggested improvement is not approval to implement it.
