# Mane Tools for Unity

Technical information about installation, etc. can be found in the [README.md](https://github.com/ManeFunction/ManeTools-Unity)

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

Runtime and editor for the same feature are documented together.

Decorators and property drawers are inspector behavior: stack decorators, and keep a single property drawer per field.

Package id: `com.manefunction.tools-unity`.
