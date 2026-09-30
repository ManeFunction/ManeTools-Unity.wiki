`Vector2HistoryCache` / `Vector3HistoryCache` extend `HistoryCache<T>` from dotNET. `GetAverage()` is the vector mean. Empty → zero. Overlapping `Append`, `Clear`, and `GetAverage` calls on one cache are serialized by the base class.

```csharp
Vector3HistoryCache trail = new(30);
trail.Append(transform.position);
Vector3 smooth = trail.GetAverage();
```
