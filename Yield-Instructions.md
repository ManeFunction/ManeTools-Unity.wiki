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
