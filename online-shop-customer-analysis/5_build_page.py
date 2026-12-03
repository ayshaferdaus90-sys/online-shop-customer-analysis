# Step 5: put all results into one file for the web page
# The page (docs/index.html) reads docs/data.js. No server needed.

import json

with open("outputs/sales.json", encoding="utf-8") as f:
    sales = json.load(f)
with open("outputs/segments.json", encoding="utf-8") as f:
    segments = json.load(f)
with open("outputs/model.json", encoding="utf-8") as f:
    model = json.load(f)

data = {"sales": sales, "segments": segments, "model": model}

with open("docs/data.js", "w", encoding="utf-8") as f:
    f.write("const DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")

print("saved docs/data.js")
print("now open docs/index.html in your browser")
