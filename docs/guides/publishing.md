# Publish your plugin

Users install a plugin with `meshroom_plugins`, which comes with Meshroom 2026.1 or newer. It
downloads the plugin from GitHub, then installs its Python packages, with the library. The user
needs neither Git nor uv.

On this page, replace `myPlugin` with the name of your plugin, `myName` with your name on GitHub,
and `<tag>` with the last [tag of the library](https://github.com/Alxiice/mrUiLibrary/tags). Use the
same name for the repository, in `pyproject.toml` and in the registry.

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
            "url": "https://github.com/myName/myPlugin",
            "versions": ["0.1.0"],
            "publisher": "myName",
            "description": "What the plugin does.",
            "authors": ["Your name"],
            "license": "MPL-2.0"
        }
    ]
}
```

Each text of `versions` is the name of a tag in the repository of the plugin.

**The `pyproject.toml`** gives the version, and the packages to install:

```toml title="pyproject.toml"
[project]
name = "myPlugin"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "mrUiLibrary @ https://github.com/Alxiice/mrUiLibrary/archive/refs/tags/<tag>.zip",
]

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

2. **Tag it** with the same text, without a `v` before it:

    ```
    git tag 0.1.0
    git push origin 0.1.0
    ```

3. **Add it to the registry,** first in `versions`, and merge it in `main`. For example, for the
   version after this one:

    ```json
    "versions": ["0.2.0", "0.1.0"]
    ```

Keep this order: Meshroom offers the new version as soon as it reads the registry, and cannot install
a tag that does not exist. It keeps its copy of the registry for three days, so users do not see a
new version at once.

!!! warning "The version must be the same text everywhere"

    In `pyproject.toml`, in the tag and in the registry. Otherwise, Meshroom always offers an update,
    or cannot install the plugin.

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

To install an older version, run `install myPlugin=0.1.0`.
````

The `update` command of Meshroom 2026.1 does not find the plugins that are already installed. This
is why the text says to remove the plugin first.
