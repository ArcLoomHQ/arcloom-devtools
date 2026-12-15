"""Generate independent Python projects. Never import a generated project here."""

from importlib.metadata import distribution
from pathlib import Path
import re

from .templates import harness_files, plugin_files, project_metadata, readme


def apache_license():
    source = Path(__file__).resolve()
    if (source.parent.parent.name == "src" and (source.parents[2] / "LICENSE").is_file()):
        template = source.parents[2] / "LICENSE"
    else:
        package = distribution("arcloom-devtools")
        template = next(item.locate() for item in package.files or ()
                        if str(item).replace(chr(92), "/").endswith(".dist-info/licenses/LICENSE"))
    text = template.read_text(encoding="utf-8")
    if "Apache License" not in text or "Version 2.0" not in text:
        raise ValueError("Missing Apache-2.0 template")
    return text


def create_project(parent, name, kind):
    if not isinstance(name, str) or not 2 <= len(name) <= 63 or not re.fullmatch(
            "[a-z][a-z0-9]*(-[a-z0-9]+)*", name):
        raise ValueError("Use a lowercase, hyphen-separated name")
    module = "arcloom_" + name.replace("-", "_")
    content = plugin_files(name, module) if kind == "plugin" else harness_files(name, module)
    files = {
        "LICENSE": apache_license(),
        "pyproject.toml": project_metadata(name, module, kind),
        "README.md": readme(name, module, kind),
        **content,
    }
    project = Path(parent) / ("arcloom-" + name)
    project.mkdir()
    for relative, text in files.items():
        (project / relative).parent.mkdir(exist_ok=True)
        with (project / relative).open("x", encoding="utf-8") as stream:
            stream.write(text)
    return project


def build_plugin(parent, name):
    """Create a new read-only tool plugin. Reject invalid names and existing directories."""
    return create_project(parent, name, "plugin")


def build_harness(parent, name):
    """Create a new managed driver and Profile with a schema-1 recipe and installed test."""
    return create_project(parent, name, "harness")
