"""Live smoke test. Adds three TOPs and leaves them editable."""
import json
from pathlib import Path
import td


def run(command):
    response = td.call(command.split())
    print(command, json.dumps(response))
    if not response["ok"]:
        raise RuntimeError(response["error"])
    return response["result"]


if __name__ == "__main__":
    if run("status")["count"]:
        raise SystemExit("Use an empty TD-Link lab")
    run("create noiseTOP noise1")
    run("create blurTOP blur1")
    run("create nullTOP out1")
    run("connect noise1 blur1")
    run("connect blur1 out1")
    run("set noise1 period 2.5")
    if abs(run("inspect noise1")["parameters"]["period"] - 2.5) > .001:
        raise SystemExit("Period verification failed")
    png = Path(run("capture out1"))
    if any(row["errors"] for row in run("errors").values()):
        raise SystemExit("TOP errors detected")
    with png.open("rb") as image:
        if image.read(8) != b"\x89PNG\r\n\x1a\n":
            raise SystemExit("Invalid PNG header")
    print("PASS", png)
