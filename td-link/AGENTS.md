# TD-Link alpha

Use the shell in this directory. Use python3 on macOS or py on Windows if needed.
For a live task, first run `python td.py status` and `python td.py list`.
If offline, print the output of `python td.py setup` for the user to run once
in TouchDesigner Textport. Wait for setup before editing. Never simulate a live result.

Operate only through td.py. Use short managed names, no paths. Inspect before
setting values. Reuse existing nodes and connections. If the lab is empty and
the user wants a demo, run `python smoke.py` once. On timeout inspect state
before retrying. Read README.md for types and limits.
After changes run `python td.py errors`, capture the final TOP and inspect the
returned PNG if image viewing is available. Report actual changes, warnings
and any unverified visual result. Do not save the project or edit other networks.
For CLI development use `python -m unittest -v` without a live project.
