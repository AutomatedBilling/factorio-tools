# Wood finishes

## Decision | 2026-12-26

Approved **Figured Birch** (wood-birch, revision 1) and **Smoked Oak** (wood-oak, revision 2). The [catalog](../../textures/index.html) records current eligibility. The [W1 building brief](../buildings/water-mill.md) covers the demonstration geometry and motion.

## Review trail

| Review | Result |
| --- | --- |
| Standard assembly | Kept Maple, Figured Birch, Walnut Burl, Smoked Oak and Mahogany. Rejected Honey Pine, Walnut, Cherry and Padauk. |
| Mixed W1 stills | Rejected Walnut Burl and Mahogany. Red drew too much attention on the machine. |
| In game | Rejected Maple. Kept the Birch recipe. Reduced Oak grain size and color contrast by 25% each. |
| Motion | Accepted both finishes on the revised water mill. |

Use Birch for both sets of paddles and decks, Oak for both foundations. Compare the [close view](../../examples/machines/watermill-w1-detail.gif) and [game view](../../examples/machines/watermill-w1-2x.gif). The historical game export adds vertical stretch. Keep that projection issue separate from the finish decisions.

## Original goal

Develop three light, three dark and three red wood candidates on the existing comparison object. Test them on a machine with flat, curved and moving surfaces. The [sawmill](../buildings/reciprocating-sawmill.md) was set aside when the loading and reset path proved difficult to read in clay.

## References and rebuild

See [map provenance and wood references](../../textures/maps/ATTRIBUTION.md), [catalog rebuild](../../textures/README.md) and the study scripts `textures/generate_wood.py` and `buildings/mills/mill_finishes.py`. The original maps provide color, roughness and OpenGL normals. Grain follows the timber and wraps around the rim.
