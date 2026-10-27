`[ManeStyle]` switches the default inspector to Mane layout: framed blocks, a fixed label column, and foldout groups. Put it on a `MonoBehaviour`, a `ScriptableObject`, or a custom inspector type. All `ManeEditor` subclasses inherit it.

To use the layout everywhere without the attribute, turn on **ManeStyle for all** in the `Mane Tools` Scene View overlay (see [[Editor Tools]]). It covers every `MonoBehaviour` and `ScriptableObject` without a custom editor of its own; Unity's built-in components and third-party custom inspectors keep their own look. The toggle is saved per project.

![ManeStyle button](Images/mane-style-button.png)

## How blocks split

```csharp
using Mane.Unity;
using UnityEngine;

[ManeStyle]
public class TestComponent : MonoBehaviour
{
    [SerializeField] private string name;

    [Space]
    [SerializeField] private float health;

    [Header("Combat")]
    [SerializeField] private float damage;

    [Foldout("Advanced")]
    [SerializeField] private float critChance;
    [SerializeField] private float critMultiplier;

    [FeatureToggle("Shield")]
    [SerializeField] private bool shieldEnabled;
    [SerializeField] private float shieldPower;
    [SerializeField] private Color shieldColor;
}
```

In a ManeStyle inspector:

- `Space` starts a new visual block.
- `Header("Title")` starts a new block and adds a section title.
- `NonBreakingSpace` adds the same gap as `Space` but does **not** split: the fields stay in the current block.
- `Foldout("Title")` starts a `FoldoutBlock` (persisted in EditorPrefs). Fields stay in that foldout until the next `Space` / `Header` / `Foldout` / `FeatureToggle`.
- `FeatureToggle("Title")` goes on a `bool` field and starts a `FeatureBlock`: the title is a checkbox bound to that field. Without a title, `[FeatureToggle]` uses the field name. The fields after it stay in the block until the next `Space` / `Header` / `Foldout` / `FeatureToggle`, and are hidden while the checkbox is off. The `bool` field itself is not drawn again.

Without `[ManeStyle]`, `Foldout` still draws a stock Unity foldout via the default inspector path, and `FeatureToggle` is a plain bold header above the `bool` field, like `Header`.

![ManeStyle blocks vs. Default Unity inspector](Images/manestyle-vs-default.png)

At first glance it can look bulkier and take more space, but for a large component it is a lifesaver that adds a strict visual structure. For a small one, use fewer splitters and you still gain that visual consistency.

## Custom inspectors

Subclass `ManeEditor` (`Mane.Unity.Editor`), assign a UXML on the editor script, and override `BuildInspector` to bind controls. If the UXML field is empty, the inspector logs an error and stays empty.

```csharp
using Mane.Unity.Editor;
using UnityEditor;
using UnityEditor.UIElements;
using UnityEngine.UIElements;

[CustomEditor(typeof(MyComponent))]
public class MyComponentEditor : ManeEditor
{
    protected override void BuildInspector(VisualElement root)
    {
        // Query named fields from the assigned UXML and wire them up.
        SerializedProperty maxWidth = serializedObject.FindProperty("_maxWidth");
        root.Require<PropertyField>("compactWidthField")?.ShowWhen(() => maxWidth.floatValue > 0f, maxWidth);
    }
}
```

Do **not** also put `[ManeStyle]` on a type that already has a custom `ManeEditor` with its own USS. The attribute is for default inspectors (or editors that should share Mane chrome).

## Reusable editor controls

| Type | Use |
| --- | --- |
| `ManeEditorStyles.Apply(root)` | Attach USS (`mie-root`, optional field layout). |
| `ManeInspectorLayout.Fill(...)` | Build default Mane blocks from serialized properties. Pass a property path as the third argument to start from that field and draw the rest yourself. |
| `ManeInspectorLayout.FieldName(path)` | Name of the element drawn for a field, `PropertyField:<path>`, the same as in Unity's default inspector. Find a field with `root.Q(ManeInspectorLayout.FieldName(path))`. |
| `FoldoutBlock` | Framed foldout with persisted state. |
| `HeaderToggle` | Section checkbox that shows/hides content. |
| `FeatureBlock` | Framed block with a `HeaderToggle` title; children go to the content the toggle shows and hides. In UXML: `<mie:FeatureBlock header="Title" toggle-path="_isEnabled">`. This is what `FeatureToggle` builds. |
| `LimitedIntField` | Int field with custom labels for 0 / negative. |
| `LimitedFloatField` | Same as `LimitedIntField`, but decimal. |
| `ChildFields.CreateRow(field, last)` | Row for a field that belongs to a parent field (see below). |

`UIElementsTools` helps with custom inspectors:

- `LoadUSS` / `LoadUXML` load assets next to a script type.
- `AddStyleSheet(element, typeof(MyControl))` attaches `MyControl.uss` from next to the script, once per element. The sheet is loaded once and shared; a missing file is logged once.
- `element.SetVisible(bool)` shows or hides an element through its display style.
- `element.ShowWhen(condition, properties)` keeps an element shown only while `condition` holds. It is checked right away and again whenever one of the properties changes.
- `root.Require<T>("name")` finds an element the UXML must have, and logs an error naming it when it is missing.
- `field.BindField(serializedObject, "m_Path")` binds a field by property path and logs an error when the path does not exist.

## Child fields

A field that belongs to the field above it, like the curve under an `EasingCurve` dropdown or the fields of a `SerializeInterface` instance, is drawn as a **child field**: a branch mark in a fixed 15px slot, then the field. `ChildFields` gives these the same layout everywhere.

This is the ManeStyle look. In a default inspector a `SerializeInterface` instance and the `EasingCurve` curve row follow Unity's own nested fields instead (no branch marks; for `SerializeInterface` also the fold arrow in the margin and indented children), so they sit next to a plain serializable class without looking different.

![ChildFields example](Images/child-fields.png)

Wrap each child with `ChildFields.CreateRow(field, last)` and add the returned row where the child should go. The row attaches its own stylesheet, so nothing else is needed.

```csharp
VisualElement parent = new();
parent.Add(ChildFields.CreateRow(new PropertyField(first), last: false)); // ├
parent.Add(ChildFields.CreateRow(new PropertyField(second), last: true));  // └
```

- `last: false` draws `├` (`ChildFields.MiddleMark`) and `last: true` draws `└` (`ChildFields.LastMark`). A single child is always `last`.
- The mark is outside the layout flow, so a row is exactly as tall as its field and spacing matches standard fields.
- A wrapped `PropertyField` drops its own left margin, so labels of every child start at the same x. Inside a ManeStyle inspector, its input also sits 6px further right than a standard input.
- USS classes, if you need to style them: `mie-child-row`, `mie-child-branch`, `mie-child-content`.
