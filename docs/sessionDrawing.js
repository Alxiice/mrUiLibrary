/**
 * Interactive drawing of the link between a node and its editor: `<session-drawing>` in a page.
 * It follows session.py and nodeLink/launcher.py, without the changes of the node.
 */

const IMAGE = "D:/photos/a.png"
const START = 1  // Brightness of a new node.

const CONTENT = `
<div class="session-boxes">
  <section data-box="node">
    <strong>The node, in Meshroom</strong>
    <small>Input: image</small><code>${IMAGE}</code>
    <small>Saved text: settings</small><code data-text="saved"></code>
    <small>Result</small><code data-text="result"></code>
    <p><button data-action="edit">Edit</button> <button data-action="compute">Compute</button></p>
  </section>
  <section data-box="messages">
    <strong>The messages</strong>
    <small>Last ones</small><code data-text="messages"></code>
  </section>
  <section data-box="editor">
    <strong>Your editor</strong>
    <small data-text="state"></small>
    <div data-text="window">
      <label>Brightness <output></output>
        <input type="range" min="0.5" max="2" step="0.1">
      </label>
      <p><button data-action="save">Save</button> <button data-action="close">Close</button></p>
    </div>
  </section>
</div>
<p class="session-message" aria-live="polite"></p>`

const toText = brightness => JSON.stringify({ brightness })
const fromText = text => text ? JSON.parse(text).brightness : START

class SessionDrawing extends HTMLElement {
    connectedCallback() {
        this.innerHTML = CONTENT
        this.saved = ""       // Text in the node.
        this.isOpen = false   // True while the editor is open.
        this.messages = ""    // The last ones.
        this.brightness = START
        this.computed = null  // Text that the result comes from.
        for (const button of this.querySelectorAll("button"))
            button.onclick = () => this[button.dataset.action]()
        this.querySelector("input").oninput = event => this.change(Number(event.target.value))
        this.show([], "The node is new, so its text is empty. Click Edit.")
    }

    edit() {
        if (this.isOpen) {
            this.messages = "→ show"
            this.show(["messages", "editor"],
                      "The editor is already open: its window comes forward.")
            return
        }
        this.isOpen = true
        const inputs = JSON.stringify({ image: IMAGE }, null, 1)
        this.messages = `→ node\n${inputs}\n${this.saved || "(empty)"}`
        this.brightness = fromText(this.saved)
        this.show(["messages", "editor"],
                  "1. Meshroom starts your editor, which connects to it.\n"
                  + "2. Meshroom sends the node: its inputs and the saved text. "
                  + (this.saved ? "It finds the work of last time."
                                : "The text is empty, so it uses its default values."))
    }

    change(brightness) {
        this.brightness = brightness
        this.show(["editor"], "Only the editor changes. The node does not know it yet.")
    }

    save() {
        this.saved = toText(this.brightness)
        this.messages = `← save\n${this.saved}\n→ saved`
        this.show(["messages", "node"],
                  "1. The editor sends its work, as a text.\n"
                  + "2. Meshroom puts the text in the node, and answers “saved”."
                  + (this.computed === null || this.computed === this.saved
                     ? "" : "\n3. The text has changed, so the result is old: click Compute."))
    }

    close() {
        const question = this.isUnsaved ? "\nThe change is lost: an UnsavedDialog asks first." : ""
        this.isOpen = false
        this.messages = ""
        this.show(["messages", "editor"],
                  "The node keeps its text. It can compute without the editor: click Compute."
                  + question)
    }

    compute() {
        this.computed = this.saved
        this.show(["node"], "The node reads its own text. It does not use the editor."
                            + (this.isUnsaved ? "\nThe change in the editor is not saved, so the "
                                                + "result does not have it." : ""))
    }

    get isUnsaved() {
        return this.isOpen && toText(this.brightness) !== this.saved
    }

    /** Update the boxes, and show which ones have just changed. */
    show(changedBoxes, message) {
        const find = name => this.querySelector(`[data-text=${name}]`)
        find("saved").textContent = this.saved || "(empty)"
        find("result").textContent =
            this.computed === null ? "Not computed"
            : `Brightness ${fromText(this.computed).toFixed(1)}`
              + (this.computed === this.saved ? "" : " (old)")
        find("messages").textContent = this.messages || "None"
        find("state").textContent =
            !this.isOpen ? "Closed" : this.isUnsaved ? "Not saved" : "Saved"
        find("window").style.visibility = this.isOpen ? "visible" : "hidden"
        this.querySelector("input").value = this.brightness
        this.querySelector("output").textContent = this.brightness.toFixed(1)
        for (const box of this.querySelectorAll("[data-box]"))
            box.classList.toggle("changed", changedBoxes.includes(box.dataset.box))
        this.querySelector(".session-message").textContent = message
    }
}

customElements.define("session-drawing", SessionDrawing)
