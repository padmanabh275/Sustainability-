from pathlib import Path

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
idx = 0
while True:
    idx = html.find("onToolResult", idx)
    if idx == -1:
        break
    print(f"\n=== onToolResult @ {idx} ===")
    print(html[max(0, idx - 200) : idx + 400])
    idx += 12
