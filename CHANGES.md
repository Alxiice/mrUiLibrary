# Changes

## 0.1.0

The first version. It needs Meshroom 2026.1 or newer, Python 3.10 or newer, and Qt 6.10 or newer.

**Windows and components**

- Dark windows that look like Meshroom, with its colors or those of the plugin.
- Bars, buttons, sliders, text and number boxes, settings with a reset, colors and paths.
- A list to reorder by dragging, and an image view with zoom and pan.
- Dialogs for the errors, the unsaved changes and a node that has changed.

**All the components**

The [reference](https://alxiice.github.io/mrUiLibrary/reference/components/) describes each of them.

- Windows and bars: `EditorWindow`, `Bar`, `StatusBar`, `ToolPanel`, `PanelTitle`.
- Buttons: `BarButton`, `BarGroup`, `UndoButtons`, `PathButton`.
- Settings: `SettingRow`, `LevelControl`, `BarSlider`, `ColorField`, `TextBox`, `NumberBox`,
  `PanelCheckBox`.
- Images and lists: `ImageView`, `ReorderList`, `ReorderRow`, `HistoryPanel`.
- Loading: `TaskProgress`, `LoadingCover`, `LoadingIndicator`.
- Saving and dialogs: `SaveStatus`, `UnsavedDialog`, `BlockedDialog`, `ErrorDialog`, `AlertDialog`.
- Colors and icons: `Theme`.

**Undo and redo**

- A stack that keeps each state of the work. A whole drag is a single step.
- A panel with the history of the changes, to go to any of them.

**Link with the node**

- A button of a node opens its editor, in a separate process with the Python of the plugin.
- The editor saves its work in the node, with its images and files. Each save can be undone in
  Meshroom.
- The editor knows when its node has changed or was deleted.

**Work in the background**

- Long jobs run in a thread, with their progress.
- The errors are shown in the window, also those of the threads.

**For the plugins**

- An example plugin with two nodes and their editors.
- Fixtures to test the windows without showing them.
- A documentation, from the first editor to the publication of a plugin.
