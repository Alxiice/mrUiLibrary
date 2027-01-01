# mrUiLibrary

Tools and components to build the windows of [Meshroom](https://github.com/alicevision/Meshroom)
plugins, in QML and Python.

A plugin with its own editor needs a window, an undo stack, and controls that look like Meshroom.
mrUiLibrary provides them, so that each plugin only writes what is specific to it.

**Status:** in development. The library has a window, an undo stack, components, and the link between
the window and its node in Meshroom.

![An image editor made with the library](docs/images/layers.png)

## Documentation

**[alxiice.github.io/mrUiLibrary](https://alxiice.github.io/mrUiLibrary/)**

- [Add the library to a plugin](https://alxiice.github.io/mrUiLibrary/start/installation/)
- [Your first editor](https://alxiice.github.io/mrUiLibrary/start/firstEditor/)
- [Try the demos](https://alxiice.github.io/mrUiLibrary/start/demos/)
- [QML components](https://alxiice.github.io/mrUiLibrary/reference/components/)
- [How the library works](https://alxiice.github.io/mrUiLibrary/internals/overview/), to change it

## Licence

mrUiLibrary is released under the [Mozilla Public License 2.0](LICENSE).
