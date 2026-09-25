# Inspector Attributes

## EditorButton

`EditorButton` marks a **parameterless** method, and the default inspector (and the ManeStyle wrapper) appends a button. The label is the method name when you omit one. You can pass your own name as the attribute parameter. Methods with parameters are skipped.

Custom `ManeEditor` UXML inspectors do **not** pick these up unless you call `EditorButton.AddTo` yourself.

```csharp
[EditorButton("Rebuild Cache (force)")]
private void RebuildCache() { /* ... */ }
[EditorButton()]
private void ValidateCache() { /* ... */ }
```

![Editor Buttons](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/editor-buttons.png)
