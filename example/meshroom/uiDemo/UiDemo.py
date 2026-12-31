__version__ = "1.0"

from meshroom.core import desc


class UiDemo(desc.InitNode):
    """
Open the demo of mrUiLibrary.

Each click on the button opens another window.
"""

    category = "Other"

    inputs = [
        desc.PushButtonParam(
            name="openDemo",
            label="Open Demo",
            description="Open a window made with mrUiLibrary.",
        ),
    ]

    def onOpenDemoClicked(self, node):
        """Open the demo. Meshroom calls this when the button is clicked."""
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
        process.start("python", ["-m", "demo", node.label])
