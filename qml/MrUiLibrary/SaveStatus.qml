import QtQuick.Controls

/**
 * Text that says whether the node of Meshroom has the current data.
 */

Label {
    required property var session
    required property bool unsaved

    text: {
        if (session.isSaving)
            return "Saving..."
        if (session.saveError)
            return `Not saved: ${session.saveError}`
        return unsaved ? "Unsaved changes" : "Saved"
    }
}
