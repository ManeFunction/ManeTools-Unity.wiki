Scales a `ParticleSystem` to the size of a `RectTransform`, for UI effects that must fit a panel or control of any size. The rect can be on the same object or on any other one.

Add it from **Add Component → Mane Tools → Components → Particle System UI Scaler**. The reference emission values are drawn with the custom `MinMaxCurve` field.

Reference values are the anchor state: particle settings tuned for one rect size. When the rect size changes, the component recalculates from the reference values:

- `Shape` module scale: the `Width Axis` follows the rect width, the `Height Axis` follows the rect height, the third axis is kept.
- Particle count follows the rect **area**, so density stays the same: emission rate over time, rate over distance, every burst count, and max particles. `Constant`, `Two Constants`, and `Curve` modes are kept.

## Example

Here is an example of the setup, using [mob-sakai](https://github.com/mob-sakai)'s [ParticleEffectForUGUI](https://github.com/mob-sakai/ParticleEffectForUGUI). It's not required, but it's the best way to handle your particle systems within Canvas, to be sure.

![Particle Scaler example](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/particle-scaler.gif)

## Workflow

1. Add the component next to the particle system. Targets and reference values are filled from the current state.
2. To change the anchor, set the rect to the reference size, tune the particle system, and press **Copy Reference Values**.
3. Resize the rect freely. The effect follows in edit mode and in play mode.

`Width Axis` and `Height Axis` are detected on copy from the emitter and shape rotation relative to the rect. For an unrotated emitter they are X / Y. For the default *Effects → Particle System* rotation `(-90, 0, 0)` they are X / Z. You can change them by hand, but the next copy detects them again.

If bursts are added or removed after the copy, only the bursts that have reference values are scaled, and the component logs a warning once. Press **Copy Reference Values** again or fix the list manually.

## Inspector

![Particle Scaler inspector](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/particle-scaler-inspector.png)

## Code API

```csharp
scaler.RectTransform = targetRect;   // re-applies on the next frame
scaler.CopyReferenceValues();        // capture the anchor state from code
scaler.Apply();                      // force an update right now
```
