from pathlib import Path

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
# chunk after toolCall handler
chunk = html[1822900:1827500]
idx = chunk.find("$prefab")
print("prefab in chunk:", idx)
print(chunk[350:1200])
