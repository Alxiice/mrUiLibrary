"""Tests of the components, through the demo."""
import pytest
from PySide6.QtCore import QEvent, QObject, QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QKeyEvent
from PySide6.QtTest import QTest

from demoWindow import DemoWindow
from mrUiLibrary import UndoStack


@pytest.fixture
def demo(qmlWarnings):
    """The window of the demo."""
    demo = DemoWindow()
    demo.window.grabWindow()  # Places the items.
    yield demo


def focusBox(demo, name):
    """Click a text box, and wait until it has selected its text."""
    demo.click(name)
    QTest.qWait(1)


def enter(demo, name, text):
    """Type a text in a box, then press Enter."""
    focusBox(demo, name)
    for character in text:
        demo.press(character)
    demo.press(Qt.Key_Return)


def testButtonIsHighlightedAndHasAShortcut(demo):
    demo.click("RedButton")
    assert demo.backend.color == "#d9534f"
    assert demo.find("RedButton").property("highlighted")
    demo.press(Qt.Key_3)
    assert demo.backend.color == "#5cb85c"
    assert not demo.find("RedButton").property("highlighted")


def testShortcutActsLikeAClick(openQml):
    window = openQml("import MrUiLibrary\nEditorWindow {\n"
                     "BarButton { id: a; description: ''; shortcut: 'A'; checkable: true }\n"
                     "BarButton { id: b; description: ''; shortcut: 'B'; checkable: true\n"
                     "enabled: false }\n"
                     "BarButton { id: c; description: ''; shortcut: 'C'; checkable: true\n"
                     "visible: false }\n"
                     "title: `${a.checked} ${b.checked} ${c.checked}` }")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    QTest.keyClick(window, Qt.Key_A)
    QTest.keyClick(window, Qt.Key_B)
    QTest.keyClick(window, Qt.Key_C)
    assert window.title() == "true false false"


def testShortcutsWaitWhileAnotherWindowHasTheKeyboard(openQml):
    stack = UndoStack("a")
    stack.add("b")
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "required property QtObject stack\nundoStack: stack\nproperty int clicks: 0\n"
                     "BarButton { description: ''; shortcut: 'Del'; onClicked: root.clicks++ }\n"
                     "Window { objectName: 'other'; visible: true } }", stack=stack)
    other = window.findChild(QObject, "other")
    for active, expected in ((other, ("b", 0)), (window, ("a", 1))):
        active.requestActivate()
        assert QTest.qWaitForWindowActive(active)
        QTest.keyClick(active, Qt.Key_Z, Qt.ControlModifier)
        QTest.keyClick(active, Qt.Key_Delete)
        assert (stack.state, window.property("clicks")) == expected


def testButtonIsUsedWithTheKeyboard(openQml):
    window = openQml("import MrUiLibrary\nEditorWindow {\nproperty int clicks: 0\ntitle: clicks\n"
                     "BarButton { onClicked: clicks++ } }")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    QTest.keyClick(window, Qt.Key_Tab)
    QTest.keyClick(window, Qt.Key_Space)
    assert window.title() == "1"


def testTabGoesFromABoxToTheNextOne(openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nColumn {\n"
                     "SettingRow { name: 'Height'; value: 0.5 }\n"
                     "LevelControl { name: 'Gain' } } }")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    window.findChild(QObject, "HeightBox").forceActiveFocus()
    for name in ("GainBox", "HeightBox"):  # Not the names, which reset the settings.
        QTest.keyClick(window, Qt.Key_Tab)
        assert window.activeFocusItem().objectName() == name


@pytest.mark.parametrize("checkable, clicks", [("true", "1"), ("false", "3")])
def testHeldKeyRepeatsUnlessTheButtonIsCheckable(app, openQml, checkable, clicks):
    window = openQml("import MrUiLibrary\nEditorWindow {\n"
                     "property int clicks: 0\ntitle: clicks\n"
                     "BarButton { description: ''; shortcut: 'A'; onClicked: clicks++\n"
                     f"checkable: {checkable} }} }}")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    for isRepeated in (False, True, True):
        app.sendEvent(window, QKeyEvent(QEvent.KeyPress, Qt.Key_A, Qt.NoModifier, "a", isRepeated))
    assert window.title() == clicks


@pytest.mark.parametrize("control", [
    "PanelCheckBox { checked: true", "BarSlider { value: 0.8", "BarButton { description: ''"])
def testDisabledControlLooksDifferent(openQml, control):
    def image(enabled):
        text = f"import MrUiLibrary\nEditorWindow {{ {control}; enabled: {enabled} }} }}"
        return openQml(text).grabWindow()

    assert image("true") == image("true")
    assert image("true") != image("false")


def testPluginChangesTheColorsOfTheButtons(openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "Component.onCompleted: { Theme.control = 'red'; Theme.active = 'lime' }\n"
                     "BarButton { width: 100; text: 'Off'; description: '' }\n"
                     "BarButton { x: 100; width: 100; text: 'On'; description: ''\n"
                     "highlighted: true } }")
    image = window.grabWindow()
    assert [image.pixelColor(x, 14).name() for x in (10, 110)] == ["#ff0000", "#00ff00"]


def testUndoButtonsAreDisabledWithoutAStack(openQml):
    window = openQml("import MrUiLibrary\nEditorWindow {\n"
                     "UndoButtons { id: buttons; undoStack: null }\n"
                     "title: buttons.buttons.map(button => button.enabled).join() }")
    assert window.title() == "false,false"


def testUndoButtonsFollowTheStack(demo):
    def enabled():
        return [demo.find(name).property("enabled") for name in ("undoButton", "redoButton")]

    assert enabled() == [False, False]
    demo.click("RedButton")
    assert enabled() == [True, False]
    demo.click("undoButton")
    assert (demo.backend.color, enabled()) == ("#2a82da", [False, True])
    demo.click("redoButton")
    assert (demo.backend.color, enabled()) == ("#d9534f", [True, False])


@pytest.mark.parametrize("typed, value", [
    ("1,5", 1.5), (".5", 0.5), ("2.", 2), ("0.256", 0.26), ("0", 0.01), ("9999", 1000)])
def testLevelIsTypedThenReset(demo, typed, value):
    box, slider = demo.find("GainBox"), demo.find("GainSlider")
    enter(demo, "GainBox", typed)
    assert float(box.property("text")) == box.property("value") == value
    demo.click("GainButton")
    assert (box.property("text"), slider.property("value")) == ("1.00", 1)


def testLevelFollowsItsSlider(demo):
    slider = demo.find("GainSlider")
    demo.click("GainSlider", slider.width() - 6)
    assert demo.find("GainBox").property("text") == "16.00"
    assert not demo.backend.undoStack.canUndo()


def testSliderAndBoxAgree(demo):
    demo.click("GainSlider", 6)
    assert demo.find("GainBox").property("value") == 0.01
    enter(demo, "GainBox", "5.06")
    assert demo.find("GainSlider").property("value") == pytest.approx(1.5, abs=0.01)


def testSliderStopsAtTheMinimum(demo):
    demo.click("GainSlider", 6)
    demo.click("GainSlider", 6)  # The value stays the same, so only the slider could move.
    slider, box = demo.find("GainSlider"), demo.find("GainBox")
    assert slider.property("value") == pytest.approx(box.property("value") ** 0.25)
    demo.click("GainButton")
    assert slider.property("value") == 1  # It still follows the value.


def testTextBoxAppliesOrCancels(demo):
    enter(demo, "nameBox", "wall")
    assert demo.backend.name == "wall"
    focusBox(demo, "nameBox")
    demo.press("x")
    demo.press(Qt.Key_Escape)
    assert (demo.backend.name, demo.find("nameBox").property("text")) == ("wall", "wall")


def testTextBoxKeepsTheTypedTextUnderAMenu(demo):
    focusBox(demo, "nameBox")
    demo.press("x")
    demo.click("nameBox", button=Qt.RightButton)
    assert demo.find("nameBox").property("text") == "x"


def testTextBoxKeepsTheTypedTextUnderAnotherWindow(demo):
    focusBox(demo, "nameBox")
    demo.press("x")
    other = DemoWindow("UiDemo_2")
    assert other.window.isActive()
    assert demo.find("nameBox").property("text") == "x"


def testTextBoxKeepsTheTypedTextWhenTheValueChanges(demo):
    focusBox(demo, "sizeBox")
    demo.press("4")
    demo.backend.setSize(100)
    demo.press("5")
    demo.press(Qt.Key_Return)
    assert demo.backend.size == 45
    demo.backend.setSize(300)
    assert demo.find("sizeBox").property("text") == "300"  # It follows the value again.


def testEnterWithoutTypingKeepsTheValue(demo):
    slider, box = demo.find("GainSlider"), demo.find("GainBox")
    demo.click("GainSlider", slider.width() * 0.6)
    value = box.property("value")
    assert float(box.property("text")) != value  # The box shows a rounded value.
    enter(demo, "GainBox", "")
    assert box.property("value") == value


def testTextBoxKeepsTheKeysOfTheShortcuts(demo):
    demo.click("RedButton")
    focusBox(demo, "nameBox")
    demo.press(Qt.Key_3)
    demo.press(Qt.Key_Z, Qt.ControlModifier)
    assert demo.backend.color == "#d9534f"


@pytest.mark.parametrize("key, shown", [(Qt.Key_Return, "b"), (Qt.Key_Escape, "a")])
def testTextBoxUsesItsKeysBeforeTheShortcuts(openQml, key, shown):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "property int uses: 0\n"
                     "title: `${box.shown} ${uses}`\n"
                     "TextBox { id: box; shown: 'a'; onSubmitted: text => shown = text }\n"
                     "Shortcut { sequences: ['Return', 'Enter', 'Escape']; onActivated: uses++ }\n"
                     "Component.onCompleted: box.forceActiveFocus() }")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    QTest.qWait(1)  # The box selects its text.
    QTest.keyClick(window, Qt.Key_B)
    QTest.keyClick(window, key)  # Applies or cancels the text, and leaves the box.
    assert window.title() == f"{shown} 0"
    QTest.keyClick(window, key)  # The box no longer has the keyboard.
    assert window.title() == f"{shown} 1"


@pytest.mark.parametrize("name", [
    "undoButton", "visibleBox", "square", "topBar", "toolPanel", "settings"])
def testClickOutsideATextBoxGivesTheKeyboardBack(demo, name):
    focusBox(demo, "nameBox")
    demo.click(name, 3, demo.find(name).height() - 3)
    demo.press(Qt.Key_3)
    assert demo.backend.color == "#5cb85c"


@pytest.mark.parametrize("typed, size", [
    ("120", 120), ("5", 20), ("999", 400), ("3000000000", 400)])
def testNumberBoxShowsTheValueThatIsKept(demo, typed, size):
    enter(demo, "sizeBox", typed)
    assert demo.backend.size == size
    assert demo.find("sizeBox").property("text") == str(size)


def testCheckBoxFollowsTheUndo(demo):
    demo.click("visibleBox")
    assert not demo.backend.visible
    demo.click("undoButton")
    assert demo.backend.visible and demo.find("visibleBox").property("checked")


def testToolPanelHasOneActiveTool(demo):
    tools = ["SelectTool", "LargerTool", "SmallerTool"]

    def active():
        return [name for name in tools if demo.find(name).property("highlighted")]

    assert active() == ["SelectTool"]
    demo.click("square")
    assert demo.backend.size == 200
    demo.click("LargerTool")
    demo.click("square")
    assert (active(), demo.backend.size) == (["LargerTool"], 220)
    demo.press(Qt.Key_Minus)
    demo.click("square")
    assert (active(), demo.backend.size) == (["SmallerTool"], 200)


def testToolPanelTakesAnyItemInAPlainWindow(openQml):
    window = openQml("import QtQuick.Controls\nimport MrUiLibrary\nApplicationWindow {\n"
                     "visible: true\n"
                     "ToolPanel {\n"
                     "BarButton { id: button; description: '' }\n"
                     "Slider { id: slider } }\n"
                     "title: `${slider.y - button.height}` }")
    window.grabWindow()  # Places the items.
    assert window.title() == "4"  # The slider is under the button, after the spacing.


def testFullScreenButton(demo):
    demo.click("fullScreenButton")
    assert demo.window.windowState() == Qt.WindowFullScreen
    assert demo.find("fullScreenButton").property("highlighted")
    demo.click("fullScreenButton")
    assert demo.window.windowState() == Qt.WindowNoState


@pytest.fixture
def setting(openQml):
    """A window with a setting, whose title says what the setting does."""
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "property real current: 0.5\n"
                     "property var said: []\n"
                     "title: said.join()\n"
                     "SettingRow { name: 'Height'; width: 400; from: -1; decimals: 1\n"
                     "value: current; defaultValue: 0\n"
                     "onPreviewed: moved => { current = moved; said = [...said, `~${moved}`] }\n"
                     "onEdited: entered => { if (entered !== 0.9) current = entered\n"
                     "said = [...said, entered] } } }")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    window.grabWindow()  # Places the items.
    yield window


def findPoint(window, name, ratio):
    """Return a point of an item, in the window."""
    item = window.findChild(QObject, name)
    return item.mapToScene(QPointF(item.width() * ratio, item.height() / 2)).toPoint()


def testSettingTellsTheMovesOfADragThenItsEnd(setting):
    QTest.mousePress(setting, Qt.LeftButton, pos=findPoint(setting, "HeightSlider", 0.75))
    for ratio in (0.5, 0.01):
        QTest.mouseMove(setting, findPoint(setting, "HeightSlider", ratio))
    assert setting.findChild(QObject, "HeightBox").property("text") == "-1.0"
    QTest.mouseRelease(setting, Qt.LeftButton, pos=findPoint(setting, "HeightSlider", 0.01))
    assert setting.title() == "~0,~-1,-1"


def findHandle(window, name, offset=0):
    """Return a point of the handle of a slider, at a distance from its center."""
    slider = window.findChild(QObject, name)
    handle = slider.property("handle")
    return handle.mapToScene(QPointF(handle.width() / 2 + offset, 6)).toPoint()


def testClickOnTheHandleChangesNothing(setting):
    slider = setting.findChild(QObject, "HeightSlider")
    point = findHandle(setting, "HeightSlider", 4)
    QTest.mousePress(setting, Qt.LeftButton, pos=point)
    QTest.mouseMove(setting, point + QPoint(1, 0))  # A hand is never still.
    QTest.mouseRelease(setting, Qt.LeftButton, pos=point + QPoint(1, 0))
    assert (setting.title(), slider.property("value")) == ("", 0.5)
    QTest.keyClick(setting, Qt.Key_Right)  # The next change is not ignored.
    assert setting.title() == "~0.6,0.6"


def testDoubleClickOnTheHandleIsOneChange(setting):
    QTest.mouseDClick(setting, Qt.LeftButton, pos=findHandle(setting, "HeightSlider", 4))
    QTest.qWait(1)
    assert (setting.title(), setting.property("current")) == ("0", 0)


def testClickOnTheHandleKeepsTheLevel(demo):
    demo.click("GainSlider", demo.find("GainSlider").width() * 0.6)
    value = demo.find("GainBox").property("value")
    QTest.mouseClick(demo.window, Qt.LeftButton, pos=findHandle(demo.window, "GainSlider", 4))
    assert demo.find("GainBox").property("value") == value


def testKeyReleasedDuringADragDoesNotEndIt(setting):
    QTest.keyPress(setting, Qt.Key_Control)
    QTest.mousePress(setting, Qt.LeftButton, pos=findPoint(setting, "HeightSlider", 0.75))
    QTest.keyRelease(setting, Qt.Key_Control)
    for ratio in (0.5, 0.01):
        QTest.mouseMove(setting, findPoint(setting, "HeightSlider", ratio))
    QTest.mouseRelease(setting, Qt.LeftButton, pos=findPoint(setting, "HeightSlider", 0.01))
    assert setting.title() == "~0,~-1,-1"  # The same as without the key.


@pytest.mark.parametrize("order", ["value: big ? 150 : 0.5; from: big ? 10 : 0; to: big ? 200 : 1",
                                   "from: big ? 10 : 0; to: big ? 200 : 1; value: big ? 150 : 0.5"])
def testSettingShowsItsValueWhenTheRangeChanges(openQml, order):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "property bool big: false\n"
                     f"SettingRow {{ name: 'Height'; {order} }} }}")
    slider = window.findChild(QObject, "HeightSlider")
    for big, value in ((True, 150), (False, 0.5)):
        window.setProperty("big", big)
        assert slider.property("value") == value


def testSettingIsReset(setting):
    QTest.mouseClick(setting, Qt.LeftButton, pos=findPoint(setting, "HeightButton", 0.5))
    assert (setting.title(), setting.property("current")) == ("0", 0)


def testDoubleClickOnTheSliderResetsTheSetting(setting):
    QTest.mouseDClick(setting, Qt.LeftButton, pos=findPoint(setting, "HeightSlider", 0.9))
    QTest.qWait(1)
    assert setting.title().endswith(",0") and setting.property("current") == 0
    assert setting.findChild(QObject, "HeightSlider").property("value") == 0


def testDoubleClickOnTheSliderResetsTheLevel(demo):
    slider = demo.find("GainSlider")
    demo.click("GainSlider", slider.width() - 6)
    assert slider.property("value") == 2
    point = slider.mapToScene(QPointF(slider.width() - 6, 10)).toPoint()
    QTest.mouseDClick(demo.window, Qt.LeftButton, pos=point)
    QTest.qWait(1)
    assert slider.property("value") == 1


@pytest.mark.parametrize("typed, value", [("0.26", "0.3"), ("-7", "-1"), ("7", "1")])
def testSettingKeepsTheTypedValueInItsRange(setting, typed, value):
    QTest.mouseClick(setting, Qt.LeftButton, pos=findPoint(setting, "HeightBox", 0.5))
    QTest.qWait(1)  # The box selects its text.
    for character in typed:
        QTest.keyClick(setting, character)
    QTest.keyClick(setting, Qt.Key_Return)
    assert setting.title() == value


def testArrowKeysEditTheSetting(setting):
    setting.findChild(QObject, "HeightSlider").forceActiveFocus()
    QTest.keyClick(setting, Qt.Key_Right)
    assert setting.title() == "~0.6,0.6"


def testSettingShowsTheValueAgainWhenItsChangeIsRefused(setting):
    QTest.mouseClick(setting, Qt.LeftButton, pos=findPoint(setting, "HeightBox", 0.5))
    QTest.qWait(1)  # The box selects its text.
    for character in "0.9":
        QTest.keyClick(setting, character)
    QTest.keyClick(setting, Qt.Key_Return)
    assert setting.findChild(QObject, "HeightSlider").property("value") == 0.5


@pytest.fixture
def colorField(openQml):
    """A window with a color, whose title says what the field does, and its open dialog."""
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "property color current: '#ff0000'\n"
                     "ColorField { value: root.current\n"
                     "onPreviewed: tried => { root.current = tried; root.title += `~${tried} ` }\n"
                     "onEdited: chosen => { root.current = chosen; root.title += chosen }\n"
                     "onPreviewCanceled: root.title += 'canceled' } }")
    window.setTitle("")
    QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(10, 10))
    dialog = window.findChild(QObject, "colorDialog")
    assert dialog.property("visible")
    assert dialog.property("selectedColor").name() == "#ff0000"
    dialog.setProperty("selectedColor", QColor("#00ff00"))
    yield window, dialog


def testColorIsShownWhileItIsChosen(colorField):
    window, dialog = colorField
    assert window.title() == "~#00ff00 "
    dialog.accept()
    assert window.title() == "~#00ff00 #00ff00"


def testCanceledColorIsNotAnEdit(colorField):
    window, dialog = colorField
    dialog.reject()
    assert window.title() == "~#00ff00 canceled"
