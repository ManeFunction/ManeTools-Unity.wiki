# Extensions and Yield

Runtime helpers in `Mane.Unity`. None of these have unique inspector UI.

## GameObject / Component / Object

```csharp
using Mane.Unity;

Camera cam = go.GetOrAddComponent<Camera>();
GameObject clone = go.Duplicate();          // sibling after source
go.SetLayerRecursively(layer);
go.SetActiveStateRecursively(false);
bool prefab = go.IsPrefab();                // scene.rootCount == 0 (runtime heuristic)

"Enemies/Grunt".Instantiate<GameObject>(parent); // Resources.Load + Instantiate
someObject.SafeDestroy();                   // Destroy vs DestroyImmediate
```

## Transform / Rect

```csharp
transform.Reset();                          // local 0, identity, scale 1
transform.RotateAround(pivot, rotation);

rt.SetLeftOffset(8f);
Rect world = rt.GetWorldCoordinates();
Rect scaled = rect.ScaleSizeBy(1.5f);
```

## Vectors

`SetX` / `Translate` / `FlipX` / `Clamp` / `Average` / `Divide` on `Vector2` and `Vector3`. `Vector2.Area`, `Vector3.Volume`, `ClosestPointOnLine`, convex `IsInPolygon`. `IsInsideRectangle` lives on `Vector2`.

```csharp
Vector3 clamped = pos.Clamp(0f, 10f);
Vector3 hit = point.ClosestPointOnLine(a, b);
```

## Scene / coroutines

```csharp
Player p = scene.GetRootComponent<Player>(); // prefers active, then inactive

StartCoroutine(task.ToCoroutine((ok, value) => { /* ... */ }));
this.Delayed(() => Fire(), .25f);
this.DelayedFrames(() => Fire(), 2);
this.TryKillCoroutine(ref _loop);
```

`Delayed` with `delay <= 0` (or `frames <= 0`) invokes immediately and returns null.

## Yield instructions

Poll a predicate every `waitSeconds`. Optional `checkPredicateFirst`. Scaled vs unscaled time:

| Type | Waits until / while | Time |
| --- | --- | --- |
| `WaitForSecondsUntil` | until true | scaled |
| `WaitForSecondsWhile` | while true | scaled |
| `WaitForSecondsRealtimeUntil` | until true | unscaled |
| `WaitForSecondsRealtimeWhile` | while true | unscaled |

```csharp
yield return new WaitForSecondsUntil(() => player.IsReady, .25f);
yield return new WaitForSecondsRealtimeWhile(() => Time.timeScale == 0, .1f);
```
