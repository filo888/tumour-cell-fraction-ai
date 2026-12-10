"""Builds site/data.json for the demo page from the notebook's outputs in results/.

Run from the repository root:  python site/make_data.py && python site/build_site.py
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RES, TILES = ROOT / "results", ROOT / "site" / "tiles"

D = pd.read_csv(RES / "specimen_predictions.csv")
PO = pd.read_csv(RES / "per_organ.csv")
SZ = pd.read_csv(RES / "specimen_size.csv")

NICE = {"Adrenal_gland": "Adrenal gland", "Bile-duct": "Bile duct", "HeadNeck": "Head & neck"}


def nice(t):
    return NICE.get(t, t.replace("_", " ").replace("-", " "))


organs = sorted(D.tissue.unique(), key=nice)
index = {t: i for i, t in enumerate(organs)}


def q(v):
    """Fractions stored as integers in 1/10,000 (enough to keep every decision at any whole-percent cut-off)."""
    return np.rint(np.asarray(v) * 10000).astype(int)


spec = np.stack([D.tissue.map(index).values, q(D["true"]), q(D.pred), q(D.lo), q(D.hi)], 1)

# The decision rule on the stored values must reproduce the paper's counts at the 20% cut-off.
t, p, lo, hi = spec[:, 1], spec[:, 2], spec[:, 3], spec[:, 4]
inad = t < 2000
assert int((inad & (p >= 2000)).sum()) == 202                     # estimate alone: inadequate called adequate
assert int((inad & (lo >= 2000)).sum()) == 20                     # with referral
assert int(((lo < 2000) & (hi >= 2000)).sum()) == 665             # referred

# Per-field counts of the six example fields (annotated vs model), as printed by the notebook's example-fields figure.
FIELDS = [("tile_f4_05.png", "Bladder", 31, 27, 32, 39), ("tile_f4_00.png", "Breast", 25, 28, 25, 22),
          ("tile_f4_01.png", "Bile duct", 9, 9, 9, 7), ("tile_f4_04.png", "Breast", 8, 5, 16, 13),
          ("tile_f4_02.png", "Breast", 0, 0, 24, 30), ("tile_f4_03.png", "Uterus", 0, 0, 13, 10)]
fields = []
for f, organ, tn, ta, an, aa in FIELDS:
    im = Image.open(TILES / f).convert("RGB").resize((360, 360), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=84)
    fields.append(dict(organ=organ, tumour=tn, tumourAI=ta, all=an, allAI=aa,
                       img="data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()))

data = dict(
    organs=[nice(o) for o in organs],
    spec=spec.tolist(),
    perOrgan=[dict(name=nice(r.tissue), mae=round(r.mae_rotation, 2), unseen=round(r.mae_unseen_organ, 2),
                   coverage=round(r.coverage, 3), n=int(r.n)) for r in PO.itertuples()],
    size=[dict(fields=int(r.fields), mae=round(r.mae, 2), lo=round(r.mae_lo, 2), hi=round(r.mae_hi, 2)) for r in SZ.itertuples()],
    fields=fields,
)
(ROOT / "site" / "data.json").write_text(json.dumps(data, separators=(",", ":")))
print("site/data.json written:", len(spec), "specimens,", len(organs), "organs")
