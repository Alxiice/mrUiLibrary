"""Folders that the user keeps for a tool."""
import json

from PySide6.QtCore import Property, QDir, QFileInfo, QObject, QSettings, QUrl, Signal, Slot


class Bookmarks(QObject):
    """The bookmarks of the user and the last folder, for the `PathButton` of a tool.

    They are saved in the settings of the user. Each tool has its own. They are read again each
    time, because several editors can be open.
    """

    changed = Signal()

    def __init__(self, toolName: str) -> None:
        super().__init__()
        self._settings: QSettings = QSettings(
            QSettings.Format.IniFormat, QSettings.Scope.UserScope, "mrPlugins", toolName)

    @Slot(str)
    def add(self, path: str) -> None:
        self._save([*(other for other in self._read() if other != path), path])

    @Slot(str)
    def remove(self, path: str) -> None:
        self._save([other for other in self._read() if other != path])

    @Slot(QUrl, result=str)
    def usePath(self, url: QUrl) -> str:
        """Return the path of a chosen file or folder. The next dialog opens in the same folder."""
        path = url.toLocalFile()
        info = QFileInfo(path)
        self._settings.setValue("folder", path if info.isDir() else info.path())
        return path

    @Slot(result=str)
    def getLastFolder(self) -> str:
        self._settings.sync()
        return str(self._settings.value("folder", QDir.homePath()))

    @Slot(str, result=QUrl)
    def toUrl(self, path: str) -> QUrl:
        return QUrl.fromLocalFile(path)

    def _read(self) -> list[str]:
        self._settings.sync()
        # In JSON, because Qt reads a list of one text as a text.
        return json.loads(str(self._settings.value("bookmarks", "[]")))

    def _save(self, paths: list[str]) -> None:
        self._settings.setValue("bookmarks", json.dumps(paths))
        self._settings.sync()
        self.changed.emit()

    paths = Property(list, _read, notify=changed)
