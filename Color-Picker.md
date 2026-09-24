# Color Picker

Editor window **Window → Mane Tools → Color Picker** (`Ctrl/Cmd+Alt+C`), plus runtime `Color` / `Color32` helpers in `Mane.Unity`. Channels are grounded to HSL + luma so the picker and the extensions agree.

```csharp
using Mane.Unity;
using UnityEngine;

Color c = Color.red;
float hue = c.GetHSL_Hue();
float luma = c.GetLuma();
string hex = c.ToHex();           // #RRGGBBAA

Color32 c32 = c;
uint packed = c32.ToUInt();     // 0xAARRGGBB
Color32 back = packed.ToColor32();

c = c.SetA(.5f).Shift(-.1f);
```

`Shift` clamps RGB. `SetR` / `SetG` / `SetB` / `SetA` / `SetRGB` return a copy (colors are structs).

From editor code: `ColorPicker.ShowWindow()`.

Right-click a `Color` field in the inspector → **Copy as a C# code** (`new Color(...)`). The picker window also shows a copyable snippet.

> **Screenshot:** `color-picker.png` — picker with RGBA, hex, HSL, luma, and C# snippet. Host at `https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/color-picker.png`.
