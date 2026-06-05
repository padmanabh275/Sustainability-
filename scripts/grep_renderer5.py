from pathlib import Path

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
for needle in ["loadPrefab", "LoadPrefab", "setTree", "applyResult", "$result", "renderResult", "updateView"]:
    idx = 0
    n = 0
    while n < 3:
        idx = html.find(needle, idx)
        if idx == -1:
            break
        print(f"\n=== {needle} @ {idx} ===")
        print(html[max(0, idx - 100) : idx + 250])
        idx += len(needle)
        n += 1
