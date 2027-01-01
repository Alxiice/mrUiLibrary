import QtQuick.Controls

/**
 * Text that says whether the node of Meshroom has the current data.
 */

Label {
    required property var session
    required property bool isUnsaved

    text: {
        if (session.isSaving)
            return "Saving..."
        if (session.saveError)
            return `Not saved: ${session.saveError}`
        return isUnsaved ? "Unsaved changes" : "Saved"
    }
}
