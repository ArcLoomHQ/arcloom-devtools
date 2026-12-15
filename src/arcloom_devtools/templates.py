"""File contents for minimal, offline projects."""

import json


def project_metadata(name, module, kind):
    entries = f'[project.entry-points."arcloom.plugins"]\n{name} = "{module}:plugin"'
    if kind == "harness":
        entries = (f'[project.entry-points."arcloom.profiles"]\n{name} = "{module}:profile"\n\n'
                   f'[project.entry-points."arcloom.drivers"]\n{name} = "{module}:driver"')
    return f"""[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "arcloom-{name}"
version = "0.1.0"
requires-python = ">=3.9"
readme = "README.md"
license = "Apache-2.0"
license-files = ["LICENSE"]
dependencies = ["arcloom>=0.1.15,<0.2"]

[project.optional-dependencies]
test = ["arcloom-devtools>=0.1,<0.2"]

{entries}

[tool.setuptools]
package-dir = {{"" = "src"}}
py-modules = ["{module}"]
"""


def plugin_files(name, module):
    code = f'''from arcloom import Plugin
from arcloom.contracts import Tool, ToolSpec


def lookup(arguments, invocation):
    return {{"example": True}}


def install(ctx):
    ctx.add_tool(Tool(ToolSpec("{module}", "Read a sample", ()), "1", lookup, effect="read"))


plugin = Plugin("{name}", "1", install)
'''
    test = f'''import unittest
from arcloom.contracts import ToolCall
from arcloom_devtools import check_tool_plugin


class PluginContract(unittest.TestCase):
    def test_installed_entry(self):
        check_tool_plugin("{name}", ToolCall("{module}", {{}}),
                          lambda obs: obs.result == {{"example": True}}, released=lambda: True)
'''
    return {"src/" + module + ".py": code, "tests/test_plugin.py": test}


def harness_files(name, module):
    code = f'''from arcloom import Managed, Profile
from arcloom.ports import Driver, Finish


def advance(view):
    return Finish(view.request.strip())


def deliver(run, view, answer):
    return answer == run.task.request.strip()


driver = Driver("{name}", "1", (), (), advance)
profile = Profile("{name}", strategy=Managed(driver, scope="demo", policy="trim-v1", deliver=deliver))
'''
    test = f'''import unittest
from arcloom.contracts import Task
from arcloom_devtools import verify


class InstalledHarness(unittest.TestCase):
    def test_profile(self):
        recipe = {{"schema": 1, "revision": "example", "profile": "{name}"}}
        verify(recipe, Task("demo", "  hello  "),
               lambda result, events: result.answer == "hello" and result.steps == 0)
'''
    recipe = {"schema": 1, "revision": "example", "profile": name}
    return {"src/" + module + ".py": code, "tests/test_harness.py": test, "recipe.json": json.dumps(recipe, indent=2) + "\n"}


def readme(name, module, kind):
    if kind == "plugin":
        usage = f'from {module} import lookup\nprint(lookup({{}}, None)["example"])'
        expected = "True"
        note = f'把 `"{name}"` 放入 Profile 的 plugins 元组，宿主会按名称加载只读工具。'
    else:
        usage = (f'from {module} import profile\nfrom arcloom.contracts import Task\n'
                 'print(profile.build().run(Task("one", "  hello  ")).answer)')
        expected = "hello"
        note = f'配方 `recipe.json` 选择已登记的 `{name}`。由应用指定身份和交付条件。'
    return f"""# arcloom-{name}

Python 3.9+ · 版本 0.1.0 · [{module}.py](src/{module}.py) 提供可独立安装的 {kind} 示例。

## 安装

在同级目录准备 arcloom、arcloom-config 和 arcloom-devtools。在本目录执行 `python -m pip install ../arcloom ../arcloom-config ../arcloom-devtools .`。示例运行时只需要内核。

## 快速开始

```python
{usage}
```

```text
{expected}
```

## 使用说明

{note}

## 测试与验证

使用干净环境安装后执行 `python -m unittest discover -s tests -v`，预期一项通过。测试通过已安装的入口加载实现。

## 许可证

[Apache-2.0](LICENSE)
"""
