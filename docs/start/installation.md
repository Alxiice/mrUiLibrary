# Add the library to a plugin

The library is a Python package, like Qt. Each plugin installs its own copy, in its `venv` folder.

This page is for those who write the code of a plugin. Its users have nothing to do: Meshroom
installs the library with the plugin. See [Publish your plugin](../guides/publishing.md).

## What you need

- [uv](https://docs.astral.sh/uv/getting-started/installation/), to install the Python packages.
- A Meshroom plugin.

## Steps

Run these commands at the root of the plugin.

1. **Add the library to the dependencies** of the plugin, in its `pyproject.toml`. For a new plugin,
   this is the whole file:

    ```toml
    [project]
    name = "myPlugin"
    version = "0.1.0"
    requires-python = ">=3.10"
    dependencies = [
        "mrUiLibrary @ https://github.com/Alxiice/mrUiLibrary/archive/refs/tags/<tag>.zip",
    ]

    [tool.uv]
    # Meshroom loads the plugin from its folder, so only the packages are installed.
    package = false
    ```

    Replace `<tag>` with the last [tag of the library](https://github.com/Alxiice/mrUiLibrary/tags).
    The library also installs Qt.

2. **Install the dependencies** in a `venv` folder, where Meshroom looks for them:

    ```
    uv venv --python 3.11 venv
    uv pip install --python venv -r pyproject.toml
    ```

    Use Python 3.11, the version of Meshroom: on Windows, the nodes are computed with the Python of
    Meshroom, and only take the packages from `venv`.

3. **Give the library to your nodes.** Put this in the `__init__.py` next to them, in
   `meshroom/<name of the plugin>/`:

    ```python title="meshroom/myPlugin/__init__.py"
    from pathlib import Path

    # The nodes import the library from their own package, as `.nodeLink`.
    venv = Path(__file__).parents[2] / "venv"
    for packages in [venv / "Lib/site-packages", *venv.glob("lib/python*/site-packages")]:
        __path__.append(str(packages / "mrUiLibrary"))
    ```

    The first folder is the one of Windows, and the others are those of Linux.

[Make your first editor](firstEditor.md){ .md-button .md-button--primary }

## Load the QML components

A QML file imports the components by their name, with a capital **M**. The Python package has a small
one:

```qml
import MrUiLibrary  // In QML.
```

```python
from mrUiLibrary import openWindow  # In Python.
```

The components are in the `venv`, where Qt does not look for them. What you have to do depends on
what reads the QML file:

| What reads the file | What to do |
|---|---|
| [`openWindow`](../reference/python.md#openwindow), or [`createEngine`](../reference/python.md#createengine) | Nothing: they tell Qt where the components are |
| Your own `QQmlApplicationEngine` | Add the folder of the components to it |
| A code editor, or `qmllint` | Give it this folder |

**With your own engine,** before it loads the file:

```python
from mrUiLibrary.window import QML_FOLDER

engine = QQmlApplicationEngine()
engine.addImportPath(QML_FOLDER)
```

**In a code editor or `qmllint`,** the folder is:

=== "Windows"

    ```
    venv/Lib/site-packages/mrUiLibrary/qml
    ```

=== "Linux"

    ```
    venv/lib/python3.11/site-packages/mrUiLibrary/qml
    ```

- In VS Code, with the **Qt Qml** extension, add its full path to the setting
  `qt-qml.qmlls.additionalImportPaths`.
- For `qmllint`, see [Check the QML files](../guides/testing.md#check-the-qml-files).

## When it does not work

| Message | Reason |
|---|---|
| `module "MrUiLibrary" is not installed` | The window is opened by an engine that does not know [the folder of the components](#load-the-qml-components) |
| `No module named 'mrUiLibrary'` | The library is not in the `venv` (step 2), or the editor runs with another Python |
| `No module named '….nodeLink'`, in the log of Meshroom | The `__init__.py` next to the nodes does not find the library (step 3), or there is no `venv` (step 2) |

## Clone a plugin that uses the library

Only do step 2: the `venv` is not in the repository.

## Update the library

Each plugin chooses its version. Change it in the address, in `pyproject.toml`, then install it:

```
uv pip install --python venv -r pyproject.toml
```
