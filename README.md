# ![mrUiLibrary](docs/images/bannerAnimated.svg)

[![Documentation](https://img.shields.io/github/actions/workflow/status/Alxiice/mrUiLibrary/documentation.yml?branch=main&label=documentation)](https://alxiice.github.io/mrUiLibrary/)
[![Tests](https://img.shields.io/github/actions/workflow/status/Alxiice/mrUiLibrary/tests.yml?branch=main&label=tests)](https://github.com/Alxiice/mrUiLibrary/actions/workflows/tests.yml)
[![Coverage](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FAlxiice%2FmrUiLibrary%2Fbadges%2Fbadges.json&query=%24.coverage&label=coverage&color=7d8bff)](https://github.com/Alxiice/mrUiLibrary/actions/workflows/tests.yml)
[![Lint](https://img.shields.io/github/actions/workflow/status/Alxiice/mrUiLibrary/lint.yml?branch=main&label=lint)](https://github.com/Alxiice/mrUiLibrary/actions/workflows/lint.yml)
[![Meshroom](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FAlxiice%2FmrUiLibrary%2Fbadges%2Fbadges.json&query=%24.meshroom&label=Meshroom&color=7d8bff)](https://github.com/alicevision/Meshroom/releases)
[![Qt](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FAlxiice%2FmrUiLibrary%2Fbadges%2Fbadges.json&query=%24.qt&label=Qt&color=7d8bff)](https://doc.qt.io/qtforpython-6/)

Tools and components to build the windows of [Meshroom](https://github.com/alicevision/Meshroom)
plugins, in QML and Python.

A plugin with its own editor needs a window, an undo stack, and controls that look like Meshroom.
mrUiLibrary provides them, so that each plugin only writes what is specific to it.

The library has a window, an undo stack, components, and the link between the window and its node in
Meshroom. See [what each version contains](CHANGES.md).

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
