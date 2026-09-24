# Property Drawers

A property drawer **replaces** the field control. Unity allows one drawer per field. A second drawer attribute on that same field is ignored, so `DropdownList` and `LayerSelector` cannot share a field.

[[Decorators]] still work on that field. They draw around the drawer instead of competing with it:

```csharp
[InfoBox("Ground checks use this layer.", InfoBoxType.Info)]
[AvailableIf(nameof(_useCustomLayer))]
[LayerSelector]
public int groundLayer;
```

Attributes below are in `Mane.Unity`. Type drawers (no attribute of your own) are linked at the bottom.

## DropdownList

Draws a `string` (stored text) or an `int` (stored index) as a popup. Anything else shows a warning instead of a dropdown.

Fixed list, or a parameterless method or property returning `string[]` (public or private, static or instance, including base types). An empty result falls back to the normal field. Dynamic options can be refreshed from the field context menu (**Refresh Options**).

```csharp
[DropdownList("Easy", "Normal", "Hard")]
public string difficulty;

[DropdownList(typeof(LevelCatalog), nameof(LevelCatalog.GetIds))]
public string levelId;
```

## Item names

Rename elements of a collection in the inspector. Put the attribute on the collection.

`ItemNameFromField` reads a nested **serialized field**. Optional `prefix` and `postfix` wrap that value.

```csharp
[ItemNameFromField(nameof(Wave.name))]
public Wave[] waves;

[ItemNameFromField(nameof(Slot.id), prefix: "#")]
public Slot[] slots;
```

`ItemNameFromString` formats `{0}` as the element index. `startingIndex` is the number used for the first element (default `0`). A label without `{0}` keeps the normal element name and shows a warning on the first element.

```csharp
[ItemNameFromString("Slot {0}", startingIndex: 1)]
public int[] slots;
```

## LayerSelector

`int` field as a Unity layer dropdown. Other types show a warning.

```csharp
[LayerSelector] public int groundLayer;
```

## Other drawers

These replace the field too, so the one-drawer rule applies. Each has its own page:

- [[Interface Serialization]] — `SerializeInterface` (managed reference) and `InterfaceOnly` (object reference)
- [[Serializable DateTime]] — `SerializableDateTime` and `SerializableDateTimeRange`, with the calendar popup
- [MinMax](https://github.com/ManeFunction/ManeTools-dotNET/wiki/MinMax) — `MinMaxInt`, `MinMaxFloat`, `MinMaxDouble` as one min/max row. The drawer swaps the endpoints if you invert them.
