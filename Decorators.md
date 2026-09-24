# Decorators

A decorator draws **around** a field. It does not replace the control. Unity runs every `DecoratorDrawer` on the field, so you can stack them, and you can stack them on top of one [[Property Drawers|property drawer]].

That is the useful part. One field can carry a message, a prefix, a postfix, a read-only lock, and an availability rule at the same time, and still use `DropdownList` or `LayerSelector` for the value itself.

```csharp
[InfoBox("Shown while debug mode is off.")]
[Prefix("$")]
[Postfix("USD")]
[AvailableIf(nameof(_debug), invert: true)]
public int price;
```

While `_debug` is false the box is visible and the field stays editable. Turn debug on and the box hides and the field disables. Prefix and postfix stay either way. `ReadOnly` can join the same stack; it always draws the field disabled and blocks paste.

All of these attributes are in `Mane.Unity`. They work with or without [[ManeStyle]].

> **Screenshot:** `inspector-attributes.png` — InfoBox, postfix, EditorButton, and a DropdownList on one component. Host at `https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/inspector-attributes.png`.

## InfoBox

Message above the field. Optional bool field, property, or parameterless method controls visibility.

Default polarity: the box is **shown when that bool is false** (a warning you hide once the condition is met). `invertCondition: true` shows it when the bool is true. If the member is missing, the box stays visible and the Console gets a warning.

Types: `Info`, `Warning`, `Error`, `None`.

On a collection the box belongs to the collection, not to each element.

```csharp
[InfoBox("Assign a prefab or this will spawn nothing.", InfoBoxType.Warning)]
public GameObject prefab;

[InfoBox("Debug scale is live", nameof(_debug), invertCondition: true)]
public float debugScale;
```

## ReadOnly

Field is drawn disabled. Paste is blocked, including the context-menu Paste item.

```csharp
[ReadOnly] public float computedHealth;
```

## Prefix / Postfix

Text immediately before or after the value. Use both on the same field.

On a list or array they rewrite the **collection title** (`prefix + label + postfix`). They do not stamp each element.

```csharp
[Prefix("$")] public int price;
[Postfix("m/s")] public float speed;

[Prefix("Waves: "), Postfix(" (authored)")]
public Wave[] waves;
```

## AvailableIf

Enable, disable, or hide a field. This is a decorator too, so it composes with the attributes above and with one property drawer.

- Constant: `[AvailableIf(false)]` or `[AvailableIf(false, hide: true)]`.
- Another member: bool field, property, or parameterless method. A sibling serialized property also works; any non-default value counts as true (so a bool must be true, a number non-zero, an object assigned).
- `invert` flips the resolved value.
- `hide: true` hides instead of disabling.

```csharp
public bool useCustomRadius;

[AvailableIf(nameof(useCustomRadius), hide: true)]
public float customRadius;
```

## EditorButton

Not a decorator. It marks a **parameterless** method, and the default inspector (and the ManeStyle wrapper) appends a button. The label is the method name when you omit one. Methods with parameters are skipped.

Custom `ManeEditor` UXML inspectors do **not** pick these up unless you call `EditorButton.AddTo` yourself.

```csharp
[EditorButton("Rebuild Cache")]
private void RebuildCache() { /* ... */ }
```
