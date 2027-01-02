# Development

These commands are for those who change the library. Run them from its folder, which must be named
`mrUiLibrary`.

## Install

```
git clone https://github.com/Alxiice/mrUiLibrary.git
cd mrUiLibrary
uv venv --python 3.11 example/venv
uv pip install --python example/venv -r pyproject.toml --group dev
```

The demos and the tests share this environment.

!!! note "On Linux"

    Replace `example/venv/Scripts/` with `example/venv/bin/` in the commands of this page.

## Tests

```
example/venv/Scripts/python -m pytest
```

The tests of the node need the code of an installed Meshroom. Without it, they are skipped. In
PowerShell:

```powershell
$env:MESHROOM_INSTALL_DIR = "$env:LOCALAPPDATA\Programs\Meshroom"
```

To see which lines the tests run:

```
example/venv/Scripts/python -m coverage run -m pytest
example/venv/Scripts/python -m coverage report -m
```

This only counts the Python code, not the QML files.

## Checks of the code

- [Ruff](https://docs.astral.sh/ruff/) finds probable mistakes and checks the style.
- [Pyright](https://github.com/microsoft/pyright) checks the types of the library, but not those of
  the example and the tests. Pylance, in VS Code, uses it too.
- [qmllint](https://doc.qt.io/qt-6/qtqml-tooling-qmllint.html) checks the QML files. The tests run
  it.

```
example/venv/Scripts/ruff check
example/venv/Scripts/python -m pyright
```

## Try a change in a plugin

A plugin uses the copy of the library that is in its `venv`. To put your version there, run this at
the root of the plugin, and again after each change:

```
uv pip install --python venv --reinstall-package mrUiLibrary <folder of the library>
```

To go back to the version of its `pyproject.toml`:

```
uv pip install --python venv -r pyproject.toml
```

!!! warning "Do not replace the copy with a link to your folder"

    The next installation would write in your folder, and replace your code.

## Release a version

Change the version in `pyproject.toml`, and say what it contains in `CHANGES.md`. Merge them in
`main`, then tag it with a `v`, such as `v0.1.0`.

Nothing else is needed: the plugins install the zip that GitHub makes for the tag.

## On GitHub

GitHub runs the tests and these checks in each pull request, and after each merge in `main`. The
tests run on Linux and on Windows, with the version of Meshroom written in
`.github/workflows/tests.yml`.

## Documentation

The pages are the Markdown files of the `docs` folder. [Zensical](https://zensical.org/docs/) makes
the site from them. To see it while you write:

```
uv pip install --python example/venv --group docs
example/venv/Scripts/zensical serve
```

Then open <http://localhost:8000>. A merge in `main` publishes the site.

Three tests keep the pages right. Two run the code of [Add the library](../start/installation.md)
and of [Your first editor](../start/firstEditor.md), and the other checks that the reference has
every component and every Python name.

### Pictures

A script makes them with the real windows. Run it again when a component changes:

```
example/venv/Scripts/python tools/pictures/makePictures.py
```
