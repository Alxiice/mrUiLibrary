---
title: Home
hide:
  - navigation
  - toc
---

<div class="home-banner" markdown>

# ![mrUiLibrary](images/bannerAnimated.svg){ .off-glb }

**Tools and components to build the windows of
[Meshroom](https://github.com/alicevision/Meshroom) plugins, in QML and Python.**

[Make your first editor](start/firstEditor.md){ .md-button .md-button--primary }
[See the components](reference/components.md){ .md-button }

![An image editor made with the library](images/layers.png)

</div>

A plugin with its own editor needs a window, an undo stack, a save, and controls that look like
Meshroom. mrUiLibrary provides them, so that you only write what is specific to your plugin.

## What you get

<div class="grid cards" markdown>

-   :lucide-app-window:{ .lg .middle } **Windows**

    ---

    Dark windows that look like Meshroom, with its colors or yours.

    [Window and colors](guides/window.md)

-   :lucide-sliders-horizontal:{ .lg .middle } **Components**

    ---

    Buttons, sliders, lists to reorder, image view, dialogs.

    [QML components](reference/components.md)

-   :lucide-undo-2:{ .lg .middle } **Undo and redo**

    ---

    Give each state to a stack. A whole drag is a single step.

    [Undo and redo](guides/undo.md)

-   :lucide-save:{ .lg .middle } **Saving in the node**

    ---

    The work is saved in the node, with its images. The editor knows when its node changes.

    [Link with the node](guides/node.md)

-   :lucide-loader:{ .lg .middle } **Background work**

    ---

    Long jobs run in a thread, with their progress. The window stays usable.

    [Work in the background](guides/background.md)

-   :lucide-flask-conical:{ .lg .middle } **Tests**

    ---

    Fixtures open your windows in the tests, without showing them.

    [Test your plugin](guides/testing.md)

</div>

## A window in a few lines

```qml
EditorWindow {
    title: "Paint"
    undoStack: backend.undoStack

    SettingRow {
        name: "Size"
        value: backend.size
        onPreviewed: value => backend.previewSize(value)  // During a drag.
        onEdited: value => backend.setSize(value)         // At the end, with an undo step.
    }
}
```

## Where to go

<div class="grid cards" markdown>

-   **You make a plugin**

    ---

    [Add the library](start/installation.md), then follow
    [Your first editor](start/firstEditor.md).

-   **You change the library**

    ---

    Read [how it works](internals/overview.md), then
    [install the tools](internals/development.md).

</div>

!!! info "In development"

    The library works, but there is no release yet. Its components can still change.
