Three Unity-side singletons, plus the engine-free [ManeSingleton](https://github.com/ManeFunction/ManeTools-dotNET/wiki/ManeSingleton) in [ManeTools-dotNET](https://github.com/ManeFunction/ManeTools-dotNET).

| Type | Backing | When to use |
| --- | --- | --- |
| `ManeSingleton<T>` | Plain C# | Domain code, no GameObject |
| `UnitySingleton<T>` | `MonoBehaviour` | Needs a scene object / `Update` |
| `ScriptableSingleton<T>` | `ScriptableObject` | Data asset, or a hidden runtime instance |

## UnitySingleton

First access to `Instance` finds a scene component (including inactive) or creates a `DontDestroyOnLoad` object named `[TypeName]`. `SetInstance` / `ClearInstance` / `IsReady()` match the [ManeSingleton](https://github.com/ManeFunction/ManeTools-dotNET/wiki/ManeSingleton).

```csharp
using Mane.Unity;
using UnityEngine;

public class AudioHub : UnitySingleton<AudioHub>
{
    public void Play(AudioClip clip) { /* ... */ }
}

AudioHub.Instance.Play(clip);
```

A second instance in `Awake` throws if another is already registered. Destroyed Unity objects count as not ready.

## ScriptableSingleton

Looks for a loaded asset first, otherwise creates a hidden runtime instance (`HideAndDontSave`). Prefer assigning an asset and calling `SetInstance` (or cloning it yourself) so play mode does not mutate the project asset.
