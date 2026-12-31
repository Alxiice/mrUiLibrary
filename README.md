# mrUiLibrary

Tools and components to build the windows of [Meshroom](https://github.com/alicevision/Meshroom)
plugins, in QML and Python.

A plugin with its own editor needs a window, an undo stack, and controls that look like Meshroom.
mrUiLibrary provides them, so that each plugin only writes what is specific to it.

**Status:** in development. The library is empty for now.

## Add it to a plugin

The library is a git submodule, at the root of the plugin. The plugin's repository must use SHA-256,
like this one.

```
git submodule add https://github.com/Alxiice/mrUiLibrary.git mrUiLibrary
```

The folder must keep the name `mrUiLibrary`, which Python uses to import it. Add
`PySide6-Essentials` to the dependencies of the plugin.

## Example

The `example` folder is a small Meshroom plugin that uses the library.

## Licence

mrUiLibrary is released under the [Mozilla Public License 2.0](LICENSE).
