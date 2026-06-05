from pathlib import Path

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
for needle in [
    "$prefab",
    "on_success",
    "onSuccess",
    "loadApp",
    "setApp",
    "replaceApp",
    "renderApp",
    "EJ=",
    "fastmcp",
]:
    idx = 0
    hits = 0
    while hits < 3:
        idx = html.find(needle, idx)
        if idx == -1:
            break
        print(f"\n=== {needle} @ {idx} ===")
        print(html[max(0, idx - 120) : idx + 280])
        idx += len(needle)
        hits += 1
