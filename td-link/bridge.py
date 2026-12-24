"""Run with the command printed by td.py setup. Copied into an Execute DAT."""
import json
import math
from pathlib import Path
import re
import time

HOME = Path.home() / ".td-link-alpha"
TYPES = {"noiseTOP", "blurTOP", "levelTOP", "nullTOP", "constantTOP"}
LIMITS = {"period": (.01, 100), "brightness": (0, 4), "opacity": (0, 1),
          "colorr": (0, 1), "colorg": (0, 1), "colorb": (0, 1)}
TAG = "td_link_alpha"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def dispatch(root, args, png):
    cmd, *a = args
    nodes = {n.name: n for n in root.children if TAG in n.tags}

    def get(name):
        check(name in nodes, "Unknown managed TOP")
        return nodes[name]

    def describe(n):
        return dict(path=n.path, type=n.type, inputs=[i.name for i in n.inputs if i],
                    parameters={p.name: p.eval() for p in n.pars() if p.name in LIMITS})

    if cmd == "status":
        return dict(version="0.1.0a1", root=root.path, count=len(nodes))
    if cmd == "list":
        return [describe(n) for n in nodes.values()]
    if cmd == "errors":
        return {n.name: dict(errors=n.errors(), warnings=n.warnings()) for n in nodes.values()}
    if cmd == "create":
        kind, name = a
        check(kind in TYPES and len(nodes) < 32, "Unsupported type or 32 TOP limit")
        check(re.fullmatch("[a-z][a-z0-9_]{0,30}", name), "Invalid name")
        check(root.op(name) is None, "Name already taken")
        n = root.create(kind, name)
        n.tags.add(TAG)
        n.nodeX, n.nodeY = (len(nodes) % 5) * 220, -(len(nodes) // 5) * 160
        return describe(n)
    if cmd == "connect":
        src, dst = map(get, a)
        check(dst.inputConnectors and not any(dst.inputs), "No free input 0")
        pending, seen = [src], set()
        while pending:
            n = pending.pop()
            check(n.path != dst.path, "Cycle refused")
            if n.path not in seen:
                seen.add(n.path)
                pending.extend(i for i in n.inputs if i)
        dst.inputConnectors[0].connect(src)
        check(dst.inputs[0] == src, "Connection failed")
        return describe(dst)
    if cmd == "set":
        name, field, value = a
        n = get(name)
        check(field in LIMITS, "Unsupported parameter")
        low, high = LIMITS[field]
        number = float(value)
        check(math.isfinite(number) and low <= number <= high, f"Expected {low}..{high}")
        p = next((p for p in n.pars() if p.name == field), None)
        check(p is not None and str(p.mode).split(".")[-1].upper() == "CONSTANT",
              "Missing or driven parameter")
        p.val = number
        return describe(n)
    if cmd == "inspect":
        return describe(get(a[0]))
    if cmd == "capture":
        n = get(a[0])
        n.cook(force=True)
        n.save(str(png), asynchronous=False)
        check(png.is_file(), "No image written")
        return str(png)
    raise ValueError("Unknown command")


def poll(root, folder):
    for path in folder.glob("*.req"):
        if not re.fullmatch("[0-9a-f]{32}", path.stem):
            continue
        busy = path.with_suffix(".busy")
        try:
            path.rename(busy)
        except FileNotFoundError:
            continue
        try:
            check(busy.stat().st_size <= 4096, "Request too large")
            req = json.loads(busy.read_text(encoding="utf8"))
            if not time.time() < req["expires"] <= time.time() + 10:
                return
            result = dispatch(root, req["args"], path.with_suffix(".png"))
            response = dict(ok=True, result=result)
        except Exception as exc:
            response = dict(ok=False, error=str(exc))
        finally:
            busy.unlink(missing_ok=True)
        temp = path.with_suffix(".out")
        temp.write_text(json.dumps(response), encoding="utf8")
        temp.replace(path.with_suffix(".json"))
        return


def onFrameStart(frame):
    poll(me.parent(), HOME)


if "source" in globals():
    HOME.mkdir(mode=0o700, exist_ok=True)
    project_root = op("/project1")
    check(project_root is not None, "Open a default project with /project1")
    check(project_root.op("td_link_lab") is None, "td_link_lab already exists")
    lab = project_root.create("baseCOMP", "td_link_lab")
    callback = lab.create("executeDAT", "td_link_bridge")
    callback.nodeY = 220
    callback.text = Path(source).read_text(encoding="utf8").split('if "source" in globals():')[0]
    callback.par.framestart = True
    callback.par.active = True
    print("TD-Link installed", lab.path)
