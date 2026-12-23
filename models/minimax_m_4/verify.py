"""Check committed native pairs, report-derived invariants and high-risk edges."""

import json
import subprocess
import sys
from itertools import combinations, pairwise
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
tool = ROOT.parents[1] / "tools/model_architecture/model_architecture.py"


def load(name):
    return json.loads((ROOT / name).read_text())


facts = load("facts.json")
layers = facts["m4 §4.2"]
main = facts["m4 §2.1 eq.1-2"]
idx = facts["m4 §2.1 eq.3-6"]
assert layers["layers"] - layers["dense_first"] == facts["derived"]["moe_layers"] == 64
assert main["key"] - main["rope"] == main["value"] == 192
assert main["heads"] * main["value"] == facts["derived"]["concat_heads"] == 24576
assert main["block"] * main["blocks"] == facts["derived"]["full_block_budget"] == 2048
assert main["block"] == idx["window"] * facts["derived"]["compressed_keys_per_full_block"] == 16
assert layers["hidden"] * 4 == facts["derived"]["patch_concat"] == 28672


def check(view, paths, groups):
    base = "minimax_m_4_" + view
    graph = load(base + ".graph.json")
    manifest = load(base + ".export.json")
    subprocess.run(
        [sys.executable, tool, "verify-png", base + ".drawio", base + ".png", base + ".export.json"],
        cwd=ROOT,
        check=True,
    )
    assert len(manifest["layout_check"]) >= 6 and not any(manifest["layout_check"].values())
    nodes = {n["id"].removeprefix("m4_"): n for n in graph["nodes"]}
    edges = {(e["source"].removeprefix("m4_"), e["target"].removeprefix("m4_")) for e in graph["edges"]}
    xml = ET.parse(ROOT / (base + ".drawio"))
    assert edges == {(e.get("source")[3:], e.get("target")[3:]) for e in xml.findall('.//mxCell[@edge="1"]')}
    assert all(
        nodes[n.get("id")[3:]]["label"] == n.get("value") for n in xml.findall('.//mxCell[@vertex="1"]')
    )
    for a, b in combinations((n for n in nodes.values() if n["label"]), 2):
        x, y, w, h = a["box"]
        u, v, l, r = b["box"]
        assert max(x, u) >= min(x + w, u + l) or max(y, v) >= min(y + h, v + r), (a["id"], b["id"])
    for path in paths:
        for link in pairwise(path.split()):
            assert link in edges, (view, link)
    for name, n in nodes.items():
        assert n["evidence"] and all(e["source"] in graph["sources"] for e in n["evidence"])
        if n["label"] in ("+", "×"):
            assert sum(b == name for a, b in edges) == 2, name
    for count, keys in groups:

        def inside(frame, key):
            x, y, w, h = frame["box"]
            a, b, c, d = nodes[key]["box"]
            return x <= a and y <= b and a + c <= x + w and b + d <= y + h

        assert any(
            n["label"] == "×" + str(count) and all(inside(nodes[k[:-5]], key) for key in keys.split())
            for k, n in nodes.items()
            if k.endswith("count")
        ), (view, keys)
    print(view, len(nodes), "vertices", len(edges), "edges")
    return edges


check(
    "architecture",
    [
        "img pair patch vt att va mlp vb patchproj merge z mix",
        "vt va vb",
        "post i5 pick load l5",
        "s weights product sum combine y",
        "f shared combine",
        "blocks selected exact cat out result",
        "x res0 out0 stream0 res1 out1 stream1 res2 out2 final head logits",
    ],
    [(32, "att va mlp vb")] + [(n, f"att{i} res{i} ff{i} out{i}") for i, n in enumerate([2, 2, 64])],
)
e = check(
    "expanded",
    [
        "v va vb",
        "vQ rotQ sim scope vs av vo va vl fc1 gelu fc2 vb proj group concat merge visual",
        "vK rotK sim",
        "vV av",
        "state add1 add2",
        "ctrl attn cat projout add1 ff m choose add2",
        "ff d choose",
        "s text bias tk list pairs raw renorm scale g weighted reduce plus y",
        "s image block ec rev pairs selected experts out weighted",
        "s raw",
        "f share plus",
        "f selected",
        "dispatch gate act product down eo scatter",
        "dispatch up product",
    ],
    [
        (68, "norm main attn cat projout add1 ff d m choose add2"),
        (32, "ln vQ vK vV rotQ rotK sim scope vs av vo va vl fc1 gelu fc2 vb"),
    ],
)
assert ("bias", "raw") not in e
e = check(
    "msa2",
    [
        "isrc inorm in xi ik ikn ikr win dot scaled sm mul reduce pool icache read bank score maxw maxh rank allow force pick ids gather",
        "probe dot",
        "win mul",
        "in iq iqview iqn iqr iqready score",
        "x norm kv kn kr write kvstore gather key qk mask prob pv cat wo",
        "norm q qh qn qr ready qk",
        "gather val pv",
        "before post tap choice resin",
        "same choice",
        "t0 dispatch select prefetch wait t5",
    ],
    [],
)
assert {a for a, b in e if b == "gather"} == {"kvstore", "ids"}
