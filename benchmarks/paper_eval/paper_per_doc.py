import collections
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.load(open(HERE / "out" / "vericite_live_types.json", encoding="utf-8"))
docs = collections.defaultdict(list)
for i in d["items"]:
    docs[i["document_id"]].append(i)
for k, v in sorted(docs.items()):
    ok = sum(x["gt_type"] == x["pred_type"] for x in v)
    cells = " ".join(
        f"{x['marker']}:{x['pred_label'][:4]}/{(x['pred_type'][5:7] if x['pred_type'] != 'NONE' else '--')}"
        for x in sorted(v, key=lambda z: z["marker"])
    )
    print(k, ok, cells)
