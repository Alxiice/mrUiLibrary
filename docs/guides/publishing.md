# Publish your plugin

Users install a plugin with `meshroom_plugins`, which comes with Meshroom 2026.1 or newer. It
downloads a zip, then installs the Python packages. The user needs neither Git nor uv.

!!! warning "The zip of GitHub does not have the library"

    GitHub makes a zip of each repository, but leaves the submodules out. Meshroom then says that
    the plugin is installed, but its nodes do not load. So your plugin needs its own zip.

On this page, replace `myPlugin` with the name of your plugin, and `myName` with your name on
GitHub. Use the same name for the repository, in `pyproject.toml` and in the registry.

## Files to add

**The registry** tells Meshroom where the plugin is. Put it at the root of the plugin:

```json title="myPlugin.json"
{
    "name": "myPlugin",
    "description": "Registry of the myPlugin plugin",
    "url": "https://github.com/myName/myPlugin",
    "fileUrl": "https://raw.githubusercontent.com/myName/myPlugin/HEAD/myPlugin.json",
    "entries": [
        {
            "name": "myPlugin",
            "url": "https://github.com/myName/myPlugin/releases/latest/download/myPlugin.zip",
            "versions": ["0.1.0"],
            "publisher": "myName",
            "description": "What the plugin does.",
            "authors": ["Your name"],
            "license": "MPL-2.0"
        }
    ]
}
```

Only write the last version in `versions`. Meshroom always installs the zip of `url`, even when the
user asks for an older version.

**The workflow** makes the zip, and adds it to a new release on GitHub. It needs no change:

```yaml title=".github/workflows/release.yml"
# Make a release with the zip that Meshroom installs, when a version is tagged.
name: Release

on:
  push:
    tags: ["v*"]

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    env:
      NAME: ${{ github.event.repository.name }}
      GH_REPO: ${{ github.repository }}
      GH_TOKEN: ${{ github.token }}
    steps:
      - uses: actions/checkout@v7
        with:
          submodules: true  # The zip of GitHub does not have them.
          path: ${{ github.event.repository.name }}  # Meshroom wants one folder in the zip.
      - run: zip -qr "$NAME.zip" "$NAME" -x "*/.git*"
      - run: gh release create "$GITHUB_REF_NAME" "$NAME.zip" --verify-tag --generate-notes
```

**The `pyproject.toml`** gives the version, and the packages to install:

```toml title="pyproject.toml"
[project]
name = "myPlugin"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["PySide6-Essentials>=6.10"]

[tool.uv]
# Meshroom loads the plugin from its folder, so only the packages are installed.
package = false
```

??? question "Do you have groups of packages, like `docs`?"

    Meshroom does not install them, but a group that needs a newer Python than `requires-python`
    still stops the installation. Zensical 0.1.8 does, for example. Say which Python the group
    needs:

    ```toml
    [dependency-groups]
    docs = ["zensical~=0.1.8"]

    [tool.uv.dependency-groups]
    docs = { requires-python = ">=3.11" }
    ```

## Release a version

1. **Change the version** in `pyproject.toml`, and merge it in `main`.

2. **Tag it.** The workflow then makes the release:

    ```
    git tag v0.1.0
    git push origin v0.1.0
    ```

3. **Wait for the zip.** It must be in the release, on the page of the plugin on GitHub.

4. **Write the same version in the registry,** in `versions`, and merge it in `main`.

Keep this order: Meshroom offers the new version as soon as it reads the registry, even if the zip
is not there yet. It keeps its copy of the registry for three days, so users do not see a new
version at once.

## Tell your users

Copy this in the README of your plugin:

````markdown
## Installation

You need [Meshroom](https://github.com/alicevision/Meshroom/releases) 2026.1 or newer. Close
Meshroom, open a terminal in its folder, then run:

**Windows (PowerShell)**

```powershell
.\meshroom_plugins.exe registry add https://raw.githubusercontent.com/myName/myPlugin/HEAD/myPlugin.json
.\meshroom_plugins.exe install myPlugin
```

**Linux**

```bash
./meshroom_plugins registry add https://raw.githubusercontent.com/myName/myPlugin/HEAD/myPlugin.json
./meshroom_plugins install myPlugin
```

To update the plugin, run `remove myPlugin`, then `install myPlugin` again.

To change its code, clone it with `git clone --recursive https://github.com/myName/myPlugin.git`.
````

The `update` command of Meshroom 2026.1 does not find the plugins that are already installed. This
is why the text says to remove the plugin first.
