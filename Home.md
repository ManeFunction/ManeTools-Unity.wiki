# Mane Tools for Unity

Editor enhancements and class extensions for Unity. Namespace `Mane.Unity` (runtime) and `Mane.Unity.Editor` (editor).

Supported from **Unity 6.0.81** (6000.0.81f1). Depends on [ManeTools-dotNET](https://github.com/ManeFunction/ManeTools-dotNET).

Add components from **Add Component → Mane Tools**.

Related packages: [ManeTools-dotNET](https://github.com/ManeFunction/ManeTools-dotNET/wiki) (engine-free types), [ManeTools-UnityUI](https://github.com/ManeFunction/ManeTools-UnityUI/wiki) (uGUI).

## Pages

- [[ManeStyle]] — framed inspectors, `ManeEditor`, foldout blocks
- [[Decorators]] — InfoBox, ReadOnly, Prefix/Postfix, AvailableIf; several can share one field
- [[Property Drawers]] — DropdownList, item names, LayerSelector; one drawer per field
- [[Serializable DateTime]] — UTC date types and calendar popup
- [[Interface Serialization]] — `SerializeInterface` vs `InterfaceOnly`
- [[Color Picker]] — window, HSL/luma/hex, `Color` / `Color32` helpers
- [[Editor Tools]] — overlay, freeze, screenshot, reference finders, hotkeys
- [[Singletons]] — `UnitySingleton`, `ScriptableSingleton`, `MainThreadDispatcher`
- [[Components]] — followers, state sync, state change detector
- [[Animator]] — randomizer, parameter reset, animation events
- [[Random and History]] — `UnityRandom`, points/colors/directions, vector caches
- [[Extensions and Yield]] — GameObject/Transform/Vector helpers and wait instructions

Runtime and editor for the same feature are documented together. Decorators and property drawers are inspector behavior: stack decorators, and keep a single property drawer per field.

## Installation

I recommend installing this package with the `OpenUPM` CLI. If you cannot use `OpenUPM`, download the package and place it anywhere in your Unity project.

1. Install `OpenUPM` if needed: `npm install -g openupm-cli`.
1. In the Unity project folder: `openupm add com.manefunction.tools-unity`.
1. Switch back to Unity and wait for the import to finish.

Package id: `com.manefunction.tools-unity`.

## Why Preview?

The code is not new, but splitting one package into several — plus UI Toolkit migration — is a great way to invent fresh bugs. Use at your own risk.
