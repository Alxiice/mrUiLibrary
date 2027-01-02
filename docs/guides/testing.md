# Test your plugin

The library has fixtures for [pytest](https://docs.pytest.org/). They open the windows without
showing them, and do not need a graphics card.

## Set up

Install pytest in the environment of your plugin:

```
uv pip install --python venv pytest
```

Then import the fixtures in the `conftest.py` of your tests:

```python title="tests/conftest.py"
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))  # The root of the plugin.

from mrUiLibrary.testing import app, openQml, qmlWarnings  # noqa: E402, F401
```

| Fixture | Use |
|---|---|
| `app` | The Qt application. Every object of Qt needs it |
| `qmlWarnings` | Fails the test if QML reports an error, which Qt only writes in the console |
| `openQml` | Opens a window from a QML text. It includes the two others |

Run your tests from the root of the plugin. On Linux, use `venv/bin/python`:

```
venv/Scripts/python -m pytest
```

## Test the data

Most of a plugin can be tested without a window:

```python
def testSizeCanBeUndone(app):
    backend = Backend(Session())
    backend.setSize(300)
    backend.undoStack.undo()
    assert backend.size == 200
```

## Test your window

```python
def testWindowShowsTheNode(qmlWarnings):
    session = Session()
    engine = openWindow(MAIN_FILE, nodeLabel="Disc_1", session=session, backend=Backend(session))
    assert engine.rootObjects()[0].title() == "Disc_1 - Disc"
```

`QTest`, from `PySide6.QtTest`, presses the keys and clicks:

```python
window = engine.rootObjects()[0]
window.requestActivate()
assert QTest.qWaitForWindowActive(window)  # The keys need the active window.
QTest.keyClick(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
```

## Test a component

```python
def testRowShowsItsValue(openQml):
    window = openQml("""
        import MrUiLibrary

        EditorWindow {
            title: row.value

            SettingRow { id: row; name: "Size"; value: 0.5 }
        }
    """)
    assert window.title() == "0.5"
```

## Check the QML files

`pyside6-qmllint` comes with Qt. Give it
[the folder of the components](../start/installation.md#load-the-qml-components):

=== "Windows"

    ```
    venv/Scripts/pyside6-qmllint -I venv/Lib/site-packages/mrUiLibrary/qml discLib/Main.qml
    ```

=== "Linux"

    ```
    venv/bin/pyside6-qmllint -I venv/lib/python3.11/site-packages/mrUiLibrary/qml discLib/Main.qml
    ```
