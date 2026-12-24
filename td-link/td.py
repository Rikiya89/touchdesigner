"""TD-Link 0.1.0a1 | CLI, Python 3.9+"""
import argparse
import json
from pathlib import Path
import sys
import time
import uuid

HOME = Path.home() / ".td-link-alpha"


def call(args, folder=HOME, timeout=6):
    if not folder.is_dir():
        raise RuntimeError("Run setup in Textport first")
    key = uuid.uuid4().hex
    temp = folder / (key + ".tmp")
    request = temp.with_suffix(".req")
    reply = temp.with_suffix(".json")
    deadline = time.time() + timeout
    try:
        temp.write_text(json.dumps(dict(args=args, expires=deadline)), encoding="utf8")
        temp.replace(request)
        while time.time() < deadline:
            if reply.exists():
                return json.loads(reply.read_text(encoding="utf8"))
            time.sleep(.05)
        raise TimeoutError("Check Frame Start and press Play. Inspect list before retrying.")
    finally:
        for path in (temp, request, reply):
            path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    specs = {"setup": "", "status": "", "list": "", "errors": "",
             "create": "type name", "connect": "source target",
             "set": "name parameter number", "inspect": "name", "capture": "name"}
    for cmd, fields in specs.items():
        sub = commands.add_parser(cmd)
        for field in fields.split():
            sub.add_argument(field)
    args = vars(parser.parse_args())
    cmd = args.pop("cmd")
    if cmd == "setup":
        path = Path(__file__).resolve().with_name("bridge.py")
        print(f"exec(compile(open({str(path)!r}, encoding='utf8').read(), 'bridge.py', 'exec'), dict(op=op, source={str(path)!r}))")
        return 0
    try:
        response = call([cmd, *args.values()])
    except Exception as exc:
        response = dict(ok=False, error=str(exc))
    print(json.dumps(response))
    return 0 if response["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
