# Animation feasibility

The agent runs this assessment during design. It adds no meeting or user approval. Use the cheapest evidence that resolves the uncertainty. A simple continuous rotor may need only a phase calculation and a clearance check.

1. Name the action the player should recognize at normal game zoom. Identify the moving and fixed parts, drive path, pivots, attachments and clearances. Identify any transmission intentionally hidden from view.
2. Trace a full cycle, including the last frame back to the first. Check that shafts, gears, asymmetric surface marks and repeating elements return to the right phase. Consider direction ambiguity at playback speed. See the [frame budget notes](../../doodads/README.md#choosing-a-ratio-for-a-fixed-frame-budget).
3. For consumed or transformed material, track one piece through entry, work, exit and replenishment. Specify what hides a reset and whether the camera can see past that cover. Estimate the visible size at 32 screen pixels per tile.
4. When uncertain, sketch key poses or run a disposable grayscale motion test under .preview/ at game scale. Check extreme positions, visibility and the wrap. Keep these diagnostics internal. Preserve the normal approvals for finished construction and animation.
5. Resolve ordinary problems independently. Record the chosen loop and any unresolved limitation in the brief or working notes. If every feasible option changes a requested feature, explain the specific conflict and offer the smallest viable change.

## Examples

**W1 water mill.** One turn of the paddle wheel and one turn of the marked upper stone close in 120 frames at 20 fps. Track a single lug and one paddle across the wrap. Check the fixed hopper supports against the swept stone and the rear bearing against the spokes.

**Gravity-fed sawmill.** A three-tile machine has about 96 screen pixels across. Before refining the frame, check a loading pose, the cut, the falling halves and the reload at that size. Can the player distinguish both halves before they vanish? Does the next log pop into view? Test a deeper bin lip or partially hidden rack if needed. If the cut remains unreadable, flag that limitation before investing in detailed variants.
