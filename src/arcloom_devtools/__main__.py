"""Project authoring and contract probes. The existing arcloom command is unchanged."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path

from arcloom.contracts import Task
from arcloom_config import preview, read_recipe

from . import build_harness, build_plugin, verify


def main(argv=None):
    parser = argparse.ArgumentParser(prog="arcloom-devtools")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create")
    create.add_argument("kind", choices=["plugin", "harness"])
    create.add_argument("name")
    create.add_argument("--parent", type=Path, default=Path.cwd())
    commands.add_parser("doctor")
    commands.add_parser("validate").add_argument("recipe", type=Path)
    test = commands.add_parser("test", help="Run a trusted read-only recipe twice")
    test.add_argument("recipe", type=Path)
    test.add_argument("request")
    test.add_argument("--expect", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "create":
            build = build_plugin if args.kind == "plugin" else build_harness
            print(build(args.parent, args.name))
        elif args.command == "doctor":
            for name in ("arcloom", "arcloom-config", "arcloom-devtools"):
                print(name, version(name))
        elif args.command == "validate":
            print(json.dumps(preview(read_recipe(args.recipe)), indent=2))
        else:
            lock = verify(read_recipe(args.recipe), Task("contract", args.request),
                          lambda result, events: result.status == "completed" and result.answer == args.expect)
            print("verified", lock["revision"], 2)
    except (ImportError, OSError, TypeError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
