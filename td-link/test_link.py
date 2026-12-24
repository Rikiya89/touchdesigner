import json
from pathlib import Path
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import time
import bridge
import td


class MockNode:
    def __init__(self, kind, name):
        self.type, self.name, self.path = kind, name, "/lab/" + name
        self.children, self.tags, self.inputs = [], set(), []
        self.inputConnectors = [SimpleNamespace(connect=self.inputs.append)]
        self.par = SimpleNamespace(name="period", mode="ParMode.CONSTANT", val=1)
        self.par.eval = lambda: self.par.val

    def create(self, kind, name):
        child = MockNode(kind, name)
        self.children.append(child)
        return child

    def op(self, name):
        return next((n for n in self.children if n.name == name), None)

    def pars(self):
        return [self.par]

    def errors(self):
        return ""

    warnings = errors


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.root = MockNode("base", "root")

    def send(self, cmd):
        return bridge.dispatch(self.root, cmd.split(), self.folder / "preview.png")

    def test_graph(self):
        self.send("create noiseTOP a")
        self.send("create blurTOP b")
        self.send("set a period 2.5")
        self.assertEqual(self.send("inspect a")["parameters"]["period"], 2.5)
        self.assertEqual(self.send("connect a b")["inputs"], ["a"])
        self.assertEqual(self.send("errors")["b"]["errors"], "")
        for bad in ("connect b a", "connect a b", "create nullTOP a", "set a period nan"):
            with self.assertRaises(ValueError):
                self.send(bad)

    def test_scope(self):
        self.root.create("noiseTOP", "manual")
        for cmd in ("inspect manual", "create nullTOP ../a", "create executeDAT a", "run x"):
            with self.assertRaises(ValueError):
                self.send(cmd)

    def test_expired(self):
        f = self.folder / ("a"*32 + ".req")
        f.write_text(json.dumps(dict(args=["create","noiseTOP","a"], expires=1)))
        bridge.poll(self.root, self.folder)
        self.assertFalse(self.root.children)

    def test_transport(self):
        with ThreadPoolExecutor() as worker:
            for cmd, ok in [("status", True), ("run", False)]:
                job = worker.submit(td.call, [cmd], self.folder, 2)
                while not job.done():
                    bridge.poll(self.root, self.folder)
                    time.sleep(.005)
                self.assertEqual(job.result()["ok"], ok)
        self.assertFalse(list(self.folder.iterdir()))

    def test_timeout(self):
        with self.assertRaises(TimeoutError):
            td.call(["status"], self.folder, .02)
        self.assertFalse(list(self.folder.iterdir()))

    def test_setup(self):
        import unittest.mock as mock
        path = Path(bridge.__file__)
        with mock.patch.object(Path, "home", return_value=self.folder):
            exec(path.read_text(encoding="utf8"), dict(op=lambda _: self.root, source=str(path)))
        lab = self.root.op("td_link_lab")
        callback = lab.op("td_link_bridge")
        self.assertTrue(callback.par.framestart)
        env = dict(me=SimpleNamespace(parent=lambda: lab))
        exec(callback.text, env)
        env["HOME"] = self.folder
        env["onFrameStart"](1)
