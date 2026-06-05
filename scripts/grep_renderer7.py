from pathlib import Path

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
idx = html.find("callHandler")
while idx != -1 and idx < 4000000:
    print(html[max(0, idx - 80) : idx + 500])
    print("---")
    idx = html.find("callHandler", idx + 12)
    if idx > 1900000:
        break
