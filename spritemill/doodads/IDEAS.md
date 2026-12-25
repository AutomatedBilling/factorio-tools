# Doodad Workshop ideas

The [Workshop README](README.md) explains how to preview the accepted mechanisms: the Scotch yoke, the spring piston and the Geneva station table.

The next pass is the centrifugal governor, the industrial bellows and the pneumatic impact hammer. Chain and sprocket drive stays on this list for later. New doodads start as untextured grayscale models; see [GROK.md](../GROK.md#untextured-models-first).

## Chain and sprocket drive

Deferred for this pass. Connect two differently sized sprockets with individual iron links. Reuse the [compression spring](springs.py) to tension the chain with an idler.

The challenge is keeping the links engaged with the teeth around a continuous loop. Let the tooth counts determine the speed ratio. Watch one link make a full circuit and check that the chain doesn't stretch or jump at the loop seam. Useful for miners, conveyors and crawler vehicles.

## Centrifugal governor

Brief for review: [centrifugal-governor.md](../briefs/centrifugal-governor.md). Spin two heavy iron balls on hinged arms around a vertical shaft. As the shaft speeds up, the balls swing outward and lift a sliding collar. Let them settle back inward as it slows. A good way to make changes in engine speed visible on steam machinery.

## Industrial bellows

Brief for review: [industrial-bellows.md](../briefs/industrial-bellows.md). Use a crank to squeeze a pleated leather chamber between two iron plates. Make the folds close one by one without stretching the leather grain. This would introduce a flexible material for furnaces and foundries.

## Geneva drive

Built. The accepted construction is the [station table](../briefs/geneva-drive.md): a pin on a continuously rotating driver enters a slot, advances the output wheel one position, then disengages. The output holds still between steps. Useful for indexing a rotary assembly table or feeding parts into a machine one at a time.

## Pneumatic impact hammer

Brief for review: [pneumatic-impact-hammer.md](../briefs/pneumatic-impact-hammer.md). Raise a heavy hammer slowly, release it into a fast strike, then let it recoil and settle. The timing should make the hammer feel heavy even without sound. Three studies reuse the piston guide and spring. A fourth study is a hinged iron mallet whose head travels in an arc.
