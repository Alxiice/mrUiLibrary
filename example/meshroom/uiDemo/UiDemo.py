__version__ = "1.0"

from meshroom.core import desc


class UiDemo(desc.InitNode):
    """
Open the demos of mrUiLibrary.

Each click on a button opens another window.
"""

    category = "Other"

    inputs = [
        desc.PushButtonParam(
            name="openComponents",
            label="Components",
            description="See every component of the library, in its different states.",
        ),
        desc.PushButtonParam(
            name="openSquare",
            label="Square",
            description="Edit a square with tools and settings. Each change can be undone.",
        ),
        desc.PushButtonParam(
            name="openLayers",
            label="Layers",
            description="Edit a list of layers, like in an image editor.",
        ),
        desc.PushButtonParam(
            name="openPlainWindow",
            label="Plain Window",
            description="Use a few components in a window of Qt, with other colors.",
        ),
    ]

    # Meshroom calls the method that has the name of the button.

    def onOpenComponentsClicked(self, node):
        self._openDemo(node, "demo.components")

    def onOpenSquareClicked(self, node):
        self._openDemo(node, "demo.square")

    def onOpenLayersClicked(self, node):
        self._openDemo(node, "demo.layers")

    def onOpenPlainWindowClicked(self, node):
        self._openDemo(node, "demo.plainWindow")

    def _openDemo(self, node, module):
        """Start the process of a demo."""
        # Temporary: the library will start the process and exchange messages with it.
        from PySide6.QtCore import QCoreApplication, QProcess, QProcessEnvironment
        process = QProcess(QCoreApplication.instance())
        environment = QProcessEnvironment()
        for name, value in node.nodeDesc.provider.runtimeEnv.items():
            environment.insert(name, value)
        # These are for Meshroom's version of Qt.
        environment.remove("QT_PLUGIN_PATH")
        environment.remove("QML2_IMPORT_PATH")
        process.setProcessEnvironment(environment)
        process.setProcessChannelMode(QProcess.ForwardedChannels)  # Errors go to the console.
        process.finished.connect(process.deleteLater)
        process.start("python", ["-m", module, node.label])
