`Vector2HistoryCache` and `Vector3HistoryCache` extend `HistoryCache<T>` from [ManeTools-dotNET](https://github.com/ManeFunction/ManeTools-dotNET/wiki/HistoryCache). `GetAverage()` is the vector mean. Empty → zero. Overlapping `Append`, `Clear`, and `GetAverage` calls on one cache are serialized by the base class.

```csharp
Vector3HistoryCache trail = new(30);
trail.Append(transform.position);
Vector3 smooth = trail.GetAverage();
```
