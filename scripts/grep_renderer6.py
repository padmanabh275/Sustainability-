from pathlib import Path
import re

html = Path(
    r"C:\Users\Padmanabh\.conda\envs\torch_env\Lib\site-packages\prefab_ui\renderer\app.html"
).read_text(encoding="utf-8")
# find action case labels
for m in re.finditer(r'case"([a-zA-Z]+)"', html[1822000:1835000]):
    print(m.group(1))
