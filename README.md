# arcloom-devtools

用命令行创建独立工具插件或受管驱动，核对配方和插件生命周期。Python 3.9+ · [版本 0.1.0](pyproject.toml) · [源码](src/arcloom_devtools/) · [Apache-2.0](LICENSE)

## 安装

将 [arcloom](https://github.com/ArcLoomHQ/arcloom) 和 [arcloom-config](https://github.com/ArcLoomHQ/arcloom-config) 检出到同级目录，在干净虚拟环境执行。

```shell
python -m pip install ../arcloom ../arcloom-config .
python -m arcloom_devtools doctor
```

## 快速开始

用临时目录生成只读工具，不导入生成的代码。

```python
from tempfile import TemporaryDirectory
from arcloom_devtools import build_plugin

with TemporaryDirectory() as folder:
    project = build_plugin(folder, "sample-notes")
    print(project.name, (project / "LICENSE").is_file())
```

```text
arcloom-sample-notes True
```

## 使用说明

在一个空目录中执行，重复使用同名路径会被拒绝。生成的项目可单独构建成 wheel。

```shell
arcloom-devtools create plugin note-search
arcloom-devtools create harness trim-desk
python -m pip install ./arcloom-note-search ./arcloom-trim-desk
arcloom-devtools validate arcloom-trim-desk/recipe.json
arcloom-devtools test arcloom-trim-desk/recipe.json "  hello  " --expect hello
```

最后应看到 `verified example 2`。`validate` 只读取声明和安装信息，`test` 执行两次可信只读配方并比对结果与运行标识。`create harness` 同时声明 `arcloom.profiles` 和 `arcloom.drivers` 两个入口。该样例只去掉字符串首尾空白，接入业务时重新定义范围和交付检查。

[契约检查](src/arcloom_devtools/contracts.py) 提供 `check_tool_plugin`、`verify` 和 `Prompt`。验证使用合成输入。开发工具不负责隔离第三方代码。旧的 `arcloom_config.scaffold` 和 `arcloom_config.contracts` 在已安装本包时仍可使用。生成的组件运行时只依赖内核。

## 测试与验证

仓库根目录运行 `python -m unittest discover -s tests -v`。回到生成项目的父目录，再用以下命令检查真实安装入口。

```shell
python -m unittest discover -s arcloom-note-search/tests -v
python -m unittest discover -s arcloom-trim-desk/tests -v
```

两个项目各通过一项测试。工具检查还会检查拒绝、装配失败、重复请求、并发与资源释放。

## 许可证

代码采用 [Apache-2.0](LICENSE)。生成的两个项目均包含完整的许可证。
