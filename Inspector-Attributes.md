## EditorButton

`EditorButton` marks a **parameterless** method, and the default inspector (and the ManeStyle wrapper) appends a button. The label is the method name when you omit one. You can pass your own name as the attribute parameter. Methods with parameters are skipped.

Custom `ManeEditor` UXML inspectors draw them too, below the UXML. In other custom editors call `EditorButton.AddTo` yourself; calling it twice on one root adds the buttons once.

Changes the method makes to the inspected object are recorded for Undo, mark the object dirty so it is saved, and are kept as prefab overrides. If the method changes **other** objects, record those yourself (`Undo.RecordObject` before the change).

```csharp
[EditorButton("Rebuild Cache (force)")]
private void RebuildCache() { /* ... */ }
[EditorButton()]
private void ValidateCache() { /* ... */ }
```

![Editor Buttons](https://raw.githubusercontent.com/wiki/ManeFunction/ManeTools-Unity/Images/editor-buttons.png)
