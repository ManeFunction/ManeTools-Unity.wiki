# Serializable DateTime

UTC `DateTime` stored as a round-trip ISO 8601 string, plus a start–end range. Inspector fields get a text row and a calendar popup. Those inspectors are [[Property Drawers]], so they own the field; [[Decorators]] can still wrap it.

```csharp
using System;
using Mane.Unity;
using UnityEngine;

public class SeasonWindow : MonoBehaviour
{
    [SerializeField] private SerializableDateTime _opens;
    [SerializeField] private SerializableDateTimeRange _active;
}
```

![SerializableDateTime inspector](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/date-time-inspector.png)

## SerializableDateTime

- Stored UTC. Invalid strings read as `DateTime.UtcNow`.
- Unspecified `DateTimeKind` is treated as UTC. Local is converted with `ToUniversalTime`.
- `Normalize` drops seconds and smaller units.
- Display format `yyyy-MM-dd HH:mm`; date-only `yyyy-MM-dd`.

```csharp
DateTime utc = SerializableDateTime.ToUtc(local);
string iso = SerializableDateTime.FormatRoundTrip(utc);
SerializableDateTime.TryParse(iso, out DateTime parsed);
```

## SerializableDateTimeRange

Constructor swaps bounds if start is after end. Default range is now → a week later. `StartString` / `EndString` expose the raw ISO strings.

## Calendar popup

The inspector button opens `CalendarPopup` (`Mane.Unity.Editor`): month grid, hour/minute sliders, UTC and local labels. Range mode has Start/End toggles; picking a start switches to end.

From editor code:

```csharp
using Mane.Unity.Editor;

CalendarPopup.Show(DateTime.UtcNow, dt => Debug.Log(dt));
CalendarPopup.ShowRange(range, updated => serializedObject.ApplyModifiedProperties());
```

![SerializableDateTime selector](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/date-time-selector.png) ![SerializableDateTime range selector](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/date-time-range-selector.png)
