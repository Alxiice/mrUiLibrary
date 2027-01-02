# Add the library to a plugin

This page is for those who write the code of a plugin. Its users install it without Git or uv: see
[Publish your plugin](../guides/publishing.md).

## What you need

- [Git](https://git-scm.com/).
- [uv](https://docs.astral.sh/uv/getting-started/installation/), to install the Python packages.
- A Meshroom plugin in a Git repository that uses SHA-256, like the one of the library.

!!! warning "Most repositories use SHA-1"

    They cannot hold this library properly. To know what yours uses:

    ```
    git rev-parse --show-object-format
    ```

    Choose SHA-256 when you create the repository of the plugin:

    ```
    git init --object-format=sha256
    ```

## Steps

Run these commands at the root of the plugin.

1. **Add the library,** as a Git submodule:

    ```
    git submodule add https://github.com/Alxiice/mrUiLibrary.git mrUiLibrary
    ```

    Keep the folder name `mrUiLibrary`: Python uses it to import the library.

2. **Add Qt to the dependencies** of the plugin, in its `pyproject.toml`. For a new plugin, this is
   the whole file:

    ```toml
    [project]
    name = "myPlugin"
    version = "0.1.0"
    dependencies = ["PySide6-Essentials>=6.10"]
    ```

3. **Install the dependencies** in a `venv` folder, where Meshroom looks for them:

    ```
    uv venv --python 3.11 venv
    uv pip install --python venv -r pyproject.toml
    ```

    Use Python 3.11, the version of Meshroom: on Windows, the nodes are computed with the Python of
    Meshroom, and only take the packages from `venv`.

4. **Give the library to your nodes.** Put this in the `__init__.py` next to them, in
   `meshroom/<name of the plugin>/`:

    ```python
    from pathlib import Path

    __path__.append(str(Path(__file__).parents[2] / "mrUiLibrary"))
    ```

[Make your first editor](firstEditor.md){ .md-button .md-button--primary }

## Clone a plugin that uses the library

A normal clone leaves the folder of the library empty. Say so in the README of your plugin:

```
git clone --recursive <address of the plugin>
```

If the plugin is already cloned:

```
git submodule update --init
```

## Update the library

Each plugin chooses its version. An update only happens when you ask for it:

```
git submodule update --remote mrUiLibrary
git add mrUiLibrary
git commit -m "Update mrUiLibrary"
```
