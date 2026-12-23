"""MiniMax-M4 logical graphs. Run this file before native export-png."""

from pathlib import Path
import sys, json, unicodedata
from itertools import pairwise

OUT = Path(__file__).resolve().parent
TOOLS = OUT.parents[1] / "tools/model_architecture"
sys.path[:0] = [str(TOOLS), str(TOOLS / "examples")]
from glm53_function_colors import FUNCTION_COLORS
from model_architecture import drawio
from routing import simplify_connections

sources = json.loads((OUT / "sources.json").read_text())
facts = json.loads((OUT / "facts.json").read_text())
colors = dict(zip("pnraickemt", FUNCTION_COLORS.values()))
# Projection, normalization, rotation, attention, index, cache, router, expert, merge, tensor.
blue, green, orange, teal = "#466581", "#417854", "#a66729", "#28766f"
L, C, R = 440, 1270, 2100
back = []
refs = {
    "stack": "m4|Fig.3, §4.2 · decoder and layer ranges",
    "vision": "m4|§2.2 Fig.4, Eq.7–8 · ViT and projector",
    "moe": "m4|Fig.3, §2.4.1 Eq.9–10, §4.2 · routing",
    "expert": "m4|SwiGLU routed expert FLOP analysis, §4.2",
    "main": "m4|§2.1 Eq.1–2, §4.2 · shared KV attention",
    "idx": "m4|§2.1 Eq.3–5 · compressed multi-head indexer",
    "time": "m4|Eq.6, Fig.3 · pre-FFN lookahead",
    "cache": "msa|§3.3 Fig.4 · optional offloaded decode",
    "diff": "msa|§2.1–2.2 · MSA to MSA2",
}


def Y(j):
    return 212 + 106 * j


def start(name, title, sub, rows):
    global g, N, pos, stem, ref
    ref = "stack"
    stem = "minimax_m_4_" + name
    g = dict(
        version=1,
        title=title,
        width=2540,
        height=Y(rows) + 81,
        background="#ffffff",
        nodes=[],
        edges=[],
        sources={k: sources[k] for k in ("m4", "msa")},
    )
    N = {}
    pos = {}
    box("title", C, 51, title, 2460, 74, "note", 37)
    box("subtitle", C, 117, sub, 2460, 50, "note", 21)
    box(
        "foot",
        C,
        Y(rows) + 30,
        "B 批量    ·    S 当前查询长度    ·    T 含历史的 KV 长度    ·    H = [B,S,7168]    ·    局部形状省略公共前缀轴    /    MiniMax-M4 Technical Report §§2, 4.2",
        2460,
        55,
        "note",
        18,
    )


def box(k, x, y, s, w, h, role, font=21, bar=None):
    assert k not in N, k
    deco = role in ("note", "panel", "frame")
    if deco:
        fill, line, ink = "none", "none", "#38516a"
    else:
        p = colors[role]
        fill, line, ink = p["fill"], p["stroke"], p["text"]
    if role == "frame":
        line = "#6e879c"
    if bar:
        fill = line = bar
        ink = "#ffffff"
    if s.startswith("新"):
        fill, line, ink = "#fff0ef", "#ce4850", "#ae2230"
    if s.startswith("旧"):
        fill, line, ink = "#edf9ee", "#529467", "#285e39"
    if s.startswith("参数"):
        fill, line, ink = "#fff5cd", "#bf912a", "#765311"
    if s.startswith("巧思"):
        ink = "#9b4d16"
    style = (
        f"rounded={int(not deco)};arcSize=14;html=0;whiteSpace=wrap;fontFamily=Arial;fontSize={font};"
        f"fontColor={ink};align=center;verticalAlign=middle;fillColor={fill};strokeColor={line};"
        f"fontStyle={int(font>19)};strokeWidth=1.4;"
    )
    if s in ("+", "×"):
        style += "shape=ellipse;"
    scope = ref
    if stem.endswith("architecture"):
        if k in {"ix", "inorm", "ikq", "compress", "index", "choose", "blocks"}:
            scope = "idx"
        if k in {"s", "textchoice", "ec", "tk", "vk", "weights"}:
            scope = "moe"
        if k == "ffn":
            scope = "expert"
    if stem.endswith("expanded") and k in {"main", "attn", "cat", "projout", "ctrl"}:
        scope = "main"
    if stem.endswith("msa2") and k in {"isrc", "inorm", "in", "same", "tap", "choice"}:
        scope = "time"
    src, loc = refs[scope].split("|")
    n = dict(
        id=k,
        label=s,
        box=[x - w / 2, y - h / 2, w, h],
        kind="decoration" if deco else "operation",
        style=style,
        status="verified",
        description=loc,
        evidence=[dict(source=src, locator=loc)],
    )
    if "停止梯度" in s:
        n["evidence"] = [dict(source="msa", locator="§3.3.1 Eq.14 · stopgrad")]
        n["description"] = n["evidence"][0]["locator"]
    if ref == "diff":
        n["evidence"].append(dict(source="m4", locator="§2.1 Eq.1–6"))
    N[k] = n
    pos[k] = (x, y)
    g["nodes"].append(n)
    return k


def panel(x, j, s, source, col=blue, w=788):
    global ref
    ref = source
    box("panel" + str(len(N)), x, Y(j), s, w, 53, "panel", 23, col)


def note(x, j, s, w=720, font=19):
    box("note" + str(len(N)), x, Y(j), s, w, 28 * len(s.splitlines()) + 18, "note", font)


def frame(x, j, end, count, w=750):
    k = "group" + str(len(N))
    box(k, x, (Y(j) + Y(end)) / 2, "", w, Y(end) - Y(j), "frame")
    box(k + "count", x - w / 2 + 65, Y(j) + 31, "×" + str(count), 108, 46, "note", 23)


def op(k, x, j, s, role="t", w=None):
    width = max(
        sum(1.85 if unicodedata.east_asian_width(c) in "WF" else 1.13 for c in l) for l in s.splitlines()
    )
    if s in ("+", "×"):
        return box(k, x, Y(j), s, 50, 50, role, 27)
    return box(k, x, Y(j), s, w or max(140, round(width * 11.5 + 54)), 54 + 25 * s.count("\n"), role)


def edge(a, b, label="", ports=(0.5, 0, 0.5, 1), pts=(), ctrl=False):
    e = dict(
        id=a + "__" + b,
        source=a,
        target=b,
        routing="straight",
        ports=ports,
        label=label,
        label_font_size=17,
        color="#287450" if ctrl else "#45596d",
    )
    if pts:
        e["points"] = pts
    if ctrl:
        e["dashed"] = True
    if label:
        e["tensor_shape"] = label
    g["edges"].append(e)


def chain(x, j, items):
    prev = None
    for z, item in enumerate(items):
        k, s, r, *shape = item
        op(k, x, j - z, s, r)
        if prev:
            edge(prev, k, shape[0] if shape else "")
        prev = k


def side(a, b, label="", ctrl=False):
    assert pos[a][1] == pos[b][1]
    p = int(pos[a][0] < pos[b][0])
    edge(a, b, label, (p, 0.5, 1 - p, 0.5), ctrl=ctrl)


def bypass(a, b, x, label="", ctrl=False):
    p = int(pos[a][0] < x)
    q = int(pos[b][0] < x)
    edge(a, b, label, (p, 0.5, q, 0.5), [(x, pos[a][1]), (x, pos[b][1])], ctrl)


def fork(a, b, label="", ctrl=False):
    x, y = pos[a]
    u, v = pos[b]
    if x == u:
        return edge(a, b, label, ctrl=ctrl)
    edge(a, b, label, (0.5, 0, 0.5, 1), [(x, (y + v) / 2), (u, (y + v) / 2)], ctrl)


def finish():
    # Simplify local vertical runs only. Preserve dedicated residual and control lanes.
    local = dict(
        g, edges=[e for e in g["edges"] if not e.get("points") and pos[e["source"]][0] == pos[e["target"]][0]]
    )
    simplify_connections(local)
    assert len({e["id"] for e in g["edges"]}) == len(g["edges"])
    for k, n in N.items():
        if n["kind"] == "operation":
            assert any(k in (e["source"], e["target"]) for e in g["edges"]), k
    for n in g["nodes"]:
        n["id"] = "m4_" + n["id"]
    for e in g["edges"]:
        for field in ("source", "target", "id"):
            e[field] = "m4_" + e[field]
    drawio(g, OUT / (stem + ".drawio"))
    (OUT / (stem + ".graph.json")).write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n")
    back.append("## " + g["title"] + "\n\n| 节点 | 操作 | 依据 |\n|---|---|---|")
    for n in N.values():
        if not n["label"]:
            continue
        e = " / ".join(i["source"] + " " + i["locator"] for i in n["evidence"])
        back.append(
            "| " + n["id"] + " | " + n["label"].replace("\n", " / ").replace("|", "∣") + " | " + e + " |"
        )
    back.append("")


def msa2():
    start(
        "msa2",
        "MiniMax-M4    /    MSA2     ·     从提前选块到精确注意力",
        "03     算子专项图      /      左 → 中传递压缩索引键     ·     中 → 右传递块编号     ·     虚线表示选择或调度依赖     ·     每列自下而上",
        27,
    )
    panel(L, 0, "01    Index K    /    学习式窗口压缩", "idx", green)
    note(L, 1, "新 2    每 4 个索引键只保留一个代表向量", 700, 22)
    note(L, 2, "巧思 B    可学习探针只在窗口内部做 Softmax。\n主分支的 K 和 V 不经过这一步。")
    chain(
        L,
        17,
        [
            ("xi", "索引输入 Xᵢ", "t"),
            ("ik", "Linear Kᵢ", "p", "H"),
            ("ikn", "逐头 Norm", "n", "1 × 128"),
            ("ikr", "RoPE 64 维  +  直通 64 维", "r", "128"),
            ("win", "同文档、不重叠的四元窗口", "t", "T × 128"),
            ("dot", "窗口键与探针点积", "a", "4 × 128"),
            ("scaled", "÷ √128", "m", "4"),
            ("sm", "Softmax  /  窗口轴", "n", "4"),
            ("mul", "×", "m", "4 个权重"),
            ("reduce", "沿窗口求和", "m", "4 × 128"),
            ("pool", "新 2    压缩键 K̄ᵢ", "i", "128"),
            ("icache", "写入索引缓存", "c", "每窗口 128"),
            ("read", "按 16 个原始位置分块", "t", "每完整块 4 × 128"),
            ("bank", "候选窗口键", "i", "D × 4 × 128"),
        ],
    )
    op("probe", L - 265, 12, "逐层探针 q̂", "p")
    side("probe", "dot", "128")
    bypass("win", "mul", L + 303, "4 × 128")
    note(L, 18, "D 为候选块数。形状按完整块表示，尾块按有效位置处理。")
    panel(C, 0, "02    Index Q    /    多头打分与块选择", "idx", green)
    chain(
        C,
        17,
        [
            ("isrc", "前馈前状态或本层输入", "t"),
            ("inorm", "第 n 层 RMSNorm", "n", "H"),
            ("in", "索引输入 Xᵢ", "t", "H"),
            ("iq", "Linear Qᵢ", "p", "H"),
            ("iqview", "拆分索引头", "t", "2048"),
            ("iqn", "逐头 Norm", "n", "16 × 128"),
            ("iqr", "RoPE 64 维  +  直通 64 维", "r", "16 × 128"),
            ("iqready", "索引查询 Qᵢ", "i", "16 × 128"),
        ],
    )
    note(C + 222, 9.37, "16 个头共用索引键", 325)
    op("score", C, 4, "Qᵢ K̄ᵢᵀ  /  √128", "a")
    edge("iqready", "score", "16 × 128")
    side("bank", "score", "D × 4 × 128")
    op("maxw", C, 3, "Max  /  每块 4 个窗口", "i")
    op("maxh", C, 2, "Max  /  16 个索引头", "i")
    op("rank", C, 1, "每个候选块一个分数", "i")
    edge("score", "maxw", "16 × D × 4")
    edge("maxw", "maxh", "16 × D")
    edge("maxh", "rank", "D")
    # Carry the scores around the query path into the selection strip.
    op("allow", C + 202, 5.1, "限制可见候选块", "i")
    bypass("rank", "allow", C + 367)
    op("force", C + 202, 6.2, "保留首块与局部块", "i")
    op("pick", C + 202, 7.3, "其余按分数补齐", "i")
    op("ids", C + 202, 8.4, "Aᵢ  /  共享块编号", "i")
    for a, b in pairwise(["allow", "force", "pick", "ids"]):
        edge(a, b, "", (0.5, 1, 0.5, 0))
    note(C - 190, 6.2, "选择规则 ↓\nK ≤ 128 个块\n强制块计入预算", 325)
    edge("in", "xi", "H", (0, 0.5, 1, 0.5), [(862, Y(15)), (862, Y(17))])
    note(C, 18, "只提前索引。主分支和索引分支复用第 n 层 RMSNorm 参数。")
    panel(R, 0, "03    Shared KV    /    原始 token 精确注意力", "main", orange)
    chain(R, 17, [("x", "当前层输入 xₙ", "t"), ("norm", "RMSNorm", "n", "H")])
    q = R + 195
    k = R - 190
    chain(
        q,
        15,
        [
            ("q", "Q 投影", "p"),
            ("qh", "拆分 128 头", "t", "32768"),
            ("qn", "逐头 Norm", "n", "128 × 256"),
            ("qr", "64 维 RoPE  +  192 维直通", "r", "128 × 256"),
            ("ready", "Q", "t", "128 × 256"),
        ],
    )
    chain(
        k,
        15,
        [
            ("kv", "KV 投影", "p"),
            ("kn", "K Norm", "n", "256"),
            ("kr", "64 维 RoPE  +  192 维直通", "r", "256"),
            ("write", "新 1   写入共享 KV", "c", "1 × 256"),
            ("kvstore", "主缓存", "c", "T × 256"),
        ],
    )
    fork("norm", "q")
    fork("norm", "kv")
    op("gather", k, 8.4, "Gather  /  读所选块", "c")
    edge("kvstore", "gather", "T × 256")
    side("ids", "gather", "K 个编号", True)
    op("key", k, 7.25, "K  /  全部通道", "t")
    edge("gather", "key", "M × 256")
    op("val", R - 225, 3, "V  /  非旋转部分", "t")
    bypass("gather", "val", R - 369)
    op("qk", R + 90, 6.2, "Q Kᵀ  /  √256", "a")
    edge("key", "qk", "M × 256", (0.5, 0, 0, 0.5), [(k, Y(6.2))])
    edge("ready", "qk", "128 × 256", (0.5, 0, 0.5, 1), [(q, Y(7.2)), (R + 90, Y(7.2))])
    for j, key, s, r in [
        (5.15, "mask", "因果掩码  j ≤ i", "i"),
        (4.1, "prob", "Softmax  /  token 轴", "n"),
        (3, "pv", "P V", "a"),
        (2, "cat", "拼接 128 个头", "t"),
        (1, "wo", "输出投影   →   H", "p"),
    ]:
        op(key, R + 90, j, s, r)
    for (a, b), v in zip(
        pairwise(["qk", "mask", "prob", "pv", "cat", "wo"]), ["128 × M"] * 3 + ["128 × 192", "24576"]
    ):
        edge(a, b, v)
    side("val", "pv", "M × 192")
    note(R, 9.61, "巧思 A   V 不做逆旋转", 342)
    note(R, 18, "M ≤ 2048 为取回的位置数，Softmax 只覆盖因果可见位置。")
    panel(L, 19, "04    Lookahead    /    状态来自哪里", "time")
    chain(
        L,
        26,
        [
            ("before", "第 n−2 层输入", "t"),
            ("prev", "MSA2", "a"),
            ("post", "+", "m"),
            ("tap", "新 3   n ≥ 3 在前馈前取出残差状态", "i"),
            ("choice", "按层取源", "t"),
            ("resin", "送至上方索引分支的 RMSNorm", "t"),
        ],
    )
    bypass("before", "post", L - 246)
    op("same", L + 250, 22, "n ≤ 2 用 xₙ", "t")
    side("same", "choice", "", True)
    note(L, 20, "层号从 1 开始。训练时对取出的状态停止梯度传播。")
    panel(C, 19, "05    解码时序    /    可选 KV 卸载", "cache")
    chain(
        C - 165,
        26,
        [
            ("t0", "n−2 注意力结束", "t"),
            ("t1", "n−2 前馈", "e"),
            ("t2", "n−1 注意力", "a"),
            ("t3", "n−1 前馈", "e"),
            ("t4", "n 层进入主分支", "t"),
            ("t5", "n 层稀疏注意力", "a"),
        ],
    )
    chain(
        C + 170,
        25,
        [
            ("dispatch", "n 层索引打分", "i"),
            ("select", "选择历史块", "i"),
            ("prefetch", "缺失块异步预取", "c"),
            ("wait", "KV 就绪", "c"),
        ],
    )
    fork("t0", "dispatch", ctrl=True)
    fork("wait", "t5", ctrl=True)
    note(C, 20, "并行次序示意，非等比例耗时。常驻块无需回读 SSD。")
    panel(R, 19, "06    M3 → M4    /    选择粒度与成本", "diff", teal)
    note(R, 20.2, "旧   GQA 分组独立选块    ·    每组 16 块 × 128 个位置", 725, 21)
    note(R, 21.4, "参数   16 × 128 → 128 × 16    /    总预算仍为 2048", 735, 21)
    note(R, 22.6, "新 1   128 个 Q 头共享同一份块列表与单头 KV", 725, 21)
    note(R, 23.8, "新 2   先压缩索引键，再对窗口和头取最大值", 725, 21)
    note(R, 25, "新 3   改变索引输入来源，给 KV 预取留出两层时间", 725, 21)
    note(R, 26.15, "每 token 每层的主 KV 容量相对 M3 降到 1/4。\n索引键的 4 倍压缩另计，两者不能相乘。")
    finish()


msa2()


def expanded():
    start(
        "expanded",
        "MiniMax-M4    /    算子展开     ·     视觉编码、残差与专家路由",
        "02     逻辑计算图     /     视觉向量 → 中栏输入     ·     F / Y 是右栏前馈输入与返回端口     ·     MSA2 对应图 03     ·     层号从 1 开始",
        28,
    )
    panel(L, 0, "01    MiniMax ViT    /    视觉特征与投影", "vision", teal)
    frame(L, 5.55, 19.5, 32)
    chain(
        L,
        27,
        [
            ("pixels", "图像或采样视频帧", "t"),
            ("resize", "宽高调整至 28 的倍数", "t"),
            ("pair", "每两帧一组  /  静态图复制", "t"),
            ("patch", "分割时空 patch", "t", "2 × 高 × 宽 × 3"),
            ("flat", "Flatten", "t", "2 × 14 × 14 × 3"),
            ("embed", "无偏置 Linear", "p", "1176"),
            ("pack", "按视觉段打包", "t", "dᵥ"),
            ("v", "视觉残差流", "t", "P × dᵥ"),
            ("ln", "LayerNorm", "n", "P × dᵥ"),
        ],
    )
    for x, key in [(L - 218, "Q"), (L, "K"), (L + 218, "V")]:
        op("v" + key, x, 18, "Linear " + key, "p")
        fork("ln", "v" + key)
        if key != "V":
            op("rot" + key, x, 17, "3D RoPE", "r")
            edge("v" + key, "rot" + key, "80 / 头")
    op("sim", L, 16, "Q Kᵀ  /  √80", "a")
    edge("rotK", "sim")
    edge("rotQ", "sim", "", (0.5, 0, 0, 0.5), [(L - 218, Y(16))])
    op("scope", L, 15, "同段双向掩码", "i")
    edge("sim", "scope", "每头 P × P")
    op("vs", L, 14, "Softmax", "n")
    edge("scope", "vs")
    op("av", L, 13, "×", "m")
    edge("vs", "av")
    edge("vV", "av", "80 / 头", (0.5, 0, 1, 0.5), [(L + 218, Y(13))])
    chain(
        L,
        12,
        [
            ("vo", "拼头与输出投影", "p"),
            ("va", "+", "m", "P × dᵥ"),
            ("vl", "LayerNorm", "n"),
            ("fc1", "Linear", "p"),
            ("gelu", "GELU", "m"),
            ("fc2", "Linear", "p"),
            ("vb", "+", "m", "P × dᵥ"),
            ("proj", "逐 patch GELU MLP", "p", "P × dᵥ"),
            ("group", "2 × 2 空间邻域", "t", "P × 7168"),
            ("concat", "Concat  /  通道轴", "m", "4 × 7168"),
            ("merge", "GELU 合并 MLP", "p", "28672"),
            ("visual", "视觉端口 Z", "t", "P/4 × 7168"),
        ],
    )
    edge("av", "vo", "80 / 头")
    bypass("v", "va", L - 343)
    bypass("va", "vb", L + 304)
    note(L - 222, 14.65, "t / h / w 各 26 维\n另 2 维直通", 210, 17)
    note(L - 203, 8.5, "dᵥ 为视觉宽度\nP 为段内 patch 数", 235, 17)
    note(L + 278, 3.68, "段内最多 4 对帧\n跨段不互看", 197, 17)
    panel(C, 0, "02    Decoder    /    注意力与前馈残差", "stack")
    frame(C, 3.52, 14.48, 68, 774)
    chain(
        C,
        16,
        [
            ("tok", "词嵌入与视觉 Z 按位置交错", "t"),
            ("state", "第 n 层输入 xₙ", "t", "H"),
            ("norm", "RMSNorm", "n", "H"),
            ("main", "Q 与共享 KV 投影、归一化及 RoPE", "p", "H"),
            ("attn", "MSA2  /  所选位置的精确注意力", "a", "Q 128 × 256  /  KV 256"),
            ("cat", "拼接各头", "t", "128 × 192"),
            ("projout", "输出投影", "p", "24576"),
            ("add1", "+", "m", "H"),
            ("ff", "前馈入口 F", "t", "H"),
        ],
    )
    op("d", C - 162, 7, "Dense  /  1–4", "e")
    op("m", C + 162, 7, "MoE  /  5–68", "e")
    fork("ff", "d")
    fork("ff", "m")
    op("choose", C, 6, "取当前层的输出 Y", "t")
    fork("d", "choose")
    fork("m", "choose")
    op("add2", C, 5, "+", "m")
    edge("choose", "add2", "H")
    op("next", C, 4, "下一层残差流", "t")
    edge("add2", "next", "H")
    bypass("state", "add1", C - 342)
    bypass("add1", "add2", C + 345)
    op("head", C, 2.65, "LM Head", "p")
    op("logits", C, 1.45, "词表 logits", "t")
    edge("next", "head", "第 68 层后 · H")
    edge("head", "logits", "B × S × 词表大小")
    op("ctrl", C + 302, 12, "Aᵢ", "i", 108)
    side("ctrl", "attn", "", True)
    note(C, 17, "第 n 层的 Aᵢ 由图 03 生成。首两层不提前索引。")
    panel(C, 18, "03    单个路由专家    /    SwiGLU", "expert", teal)
    op("dispatch", C, 27, "按专家编号分发输入 F", "t")
    op("gate", C - 173, 26, "Gate 投影", "p")
    op("up", C + 173, 26, "Up 投影", "p")
    fork("dispatch", "gate")
    fork("dispatch", "up")
    op("act", C - 173, 25, "SiLU", "m")
    edge("gate", "act", "Nₑ × 5120")
    op("product", C, 24, "×", "m")
    edge("act", "product", "", (0.5, 0, 0, 0.5), [(C - 173, Y(24))])
    edge("up", "product", "Nₑ × 5120", (0.5, 0, 1, 0.5), [(C + 173, Y(24))])
    chain(
        C,
        23,
        [
            ("down", "Down 投影", "p"),
            ("eo", "专家输出 Eₑ", "e", "Nₑ × 7168"),
            ("scatter", "按 token 还原顺序", "t", "Nₑ × 7168"),
        ],
    )
    edge("product", "down", "Nₑ × 5120")
    note(C, 19.6, "Nₑ 是分给专家 e 的 token 数。\n输入宽度 7168，两个并行投影各自输出 5120 维。")
    panel(R, 0, "04    MoE    /    按模态选择与合并", "moe", teal)
    chain(
        R,
        27,
        [
            ("f", "前馈输入 F", "t"),
            ("route", "Router Linear", "p", "H"),
            ("sig", "Sigmoid", "m", "384 logits"),
            ("s", "无偏置亲和分数 s", "k", "384"),
        ],
    )
    a, b = R - 165, R + 165
    chain(
        a,
        23,
        [
            ("text", "文本 token", "t"),
            ("bias", "加路由偏置 b", "k", "384"),
            ("tk", "Top-4  /  专家轴", "i", "s + b"),
            ("list", "入选专家编号", "i", "4"),
        ],
    )
    chain(
        b,
        23,
        [
            ("image", "连续视觉块", "t"),
            ("block", "按专家分列", "t", "L × 384"),
            ("ec", "Top-c  /  token 轴", "i", "384 × L"),
            ("rev", "按 token 反查专家", "i", "384 × c"),
        ],
    )
    fork("s", "text")
    fork("s", "image")
    op("pairs", R, 19, "有效的 token–专家配对", "i")
    fork("list", "pairs")
    fork("rev", "pairs")
    chain(
        R,
        18,
        [
            ("raw", "读取原始 s", "k"),
            ("renorm", "对每个 token 的已选专家归一化", "n"),
            ("scale", "乘路由尺度 γ", "m"),
            ("g", "稀疏权重 g", "k", "未选项为 0"),
        ],
    )
    edge("pairs", "raw")
    bypass("s", "raw", R - 315)
    op("selected", R + 163, 13, "分发 F 至所选专家", "e")
    bypass("pairs", "selected", R + 310)
    edge("f", "selected", "", (1, 0.5, 0.5, 1), [(R + 384, Y(27)), (R + 384, Y(13.85)), (R + 163, Y(13.85))])
    op("experts", R + 163, 12, "SwiGLU  /  见左栏", "e")
    edge("selected", "experts", "Nₑ × 7168")
    op("out", R + 163, 11, "还原 Eₑ", "t")
    edge("experts", "out", "Nₑ × 7168")
    op("weighted", R, 10, "×", "m")
    edge("out", "weighted", "", (0.5, 0, 1, 0.5), [(R + 163, Y(10))])
    edge("g", "weighted")
    op("reduce", R, 9, "按 token 求和", "m")
    edge("weighted", "reduce", "g × Eₑ")
    op("share", R - 204, 8, "共享专家 × 1", "e")
    bypass("f", "share", R - 384)
    op("plus", R, 8, "+", "m")
    side("share", "plus")
    edge("reduce", "plus", "H")
    op("y", R, 7, "返回前馈输出 Y", "t")
    edge("plus", "y", "H")
    note(R, 1.1, "巧思 C    文本选专家，视觉由专家选择 token", 710, 22)
    note(R, 2.18, "文本选择看 s + b，混合权重只读 s。\n训练时只有文本负载更新偏置，视觉不参与。")
    note(
        R,
        3.54,
        "视觉块含 L 个连续视觉 token，每个专家的容量为\nc = min(⌈4L / 384⌉, L)。单个视觉 token 的专家数可变。",
    )
    note(R, 5.1, "两种模态都在专家轴归一化\ngᵢₑ = γ sᵢₑ / Σ sᵢₑ′    ·    求和仅覆盖当前入选专家", 710, 20)
    note(R - 167, 12, "384 个路由专家\n共享专家独立执行\n中间维度均为 5120", 266, 17)
    finish()


expanded()


def overview():
    start(
        "architecture",
        "MiniMax-M4    /    原生多模态 MoE     ·     架构总览",
        "01     2.74T 总参数     /     66B 每 token 激活     /     1M 上下文     /     68 层     /     7168 隐藏维度     ·     官方报告口径",
        26,
    )
    panel(C, 0, "语言主干    /    68 层，按索引与前馈划分", "stack")
    chain(
        C,
        25,
        [
            ("text", "文本 token", "t"),
            ("emb", "词嵌入", "p", "B × Sₜ"),
            ("mix", "按原序交错视觉与文本向量", "t", "Sₜ × 7168"),
            ("x", "输入残差流", "t", "H"),
        ],
    )
    last = "x"
    for i, (j, num, span, src, ffn) in enumerate(
        [
            (21, 2, "1–2", "本层输入", "稠密 FFN"),
            (15, 2, "3–4", "提前两层", "稠密 FFN"),
            (9, 64, "5–68", "提前两层", "MoE"),
        ]
    ):
        frame(C, j - 3.57, j + 0.55, num, 720)
        note(C + 224, j - 2.62, "层 " + span, 216, 20)
        att = "att" + str(i)
        a = "res" + str(i)
        f = "ff" + str(i)
        b = "out" + str(i)
        chain(
            C, j, [(att, "MSA2  /  " + src, "a"), (a, "+", "m", "H"), (f, ffn, "e", "H"), (b, "+", "m", "H")]
        )
        edge(last, att, "H")
        bypass(last, a, C - 294)
        bypass(a, b, C + 294)
        if i < 2:
            last = "stream" + str(i)
            op(last, C, j - 5, "层 " + span + " 输出", "t")
            edge(b, last, "H")
            note(C - 196, j - 4.03, ["索引输入切换", "前馈切换"][i], 280, 17)
    edge("out2", op("final", C, 4.55, "最终隐藏状态", "t"), "H")
    chain(
        C,
        3.4,
        [
            ("head", "LM Head", "p"),
            ("logits", "词表 logits", "t", "B × S × 词表大小"),
            ("sample", "下一 token", "t", "解码策略"),
        ],
    )
    edge("final", "head", "H")
    panel(L, 0, "MSA2    /    全部 68 层    ·    详见图 03", "main", orange)
    a = L - 185
    b = L + 185
    chain(
        a,
        13,
        [
            ("ix", "取索引源", "t"),
            ("inorm", "RMSNorm", "n", "H"),
            ("ikq", "索引 Q / K", "p", "H"),
            ("compress", "新 2   仅压缩索引键", "i", "Kᵢ 128"),
            ("index", "点积与跨头、跨窗 Max", "i", "每块 4 个键"),
            ("choose", "首块与局部块必选", "i", "块分数"),
            ("blocks", "Top-128 块", "i", "块预算含必选项"),
        ],
    )
    chain(
        b,
        13,
        [
            ("local", "当前层输入", "t"),
            ("norm", "RMSNorm", "n", "H"),
            ("proj", "Q / KV 投影", "p", "H"),
            ("rope", "逐头 Norm 与部分 RoPE", "r", "Q 128 头  /  KV 1 头"),
            ("kv", "新 1   单向量 KV 缓存", "c", "每位置 256"),
            ("available", "历史与当前 KV", "c", "T × 256"),
            ("selected", "Gather", "c", "T × 256"),
        ],
    )
    side("blocks", "selected", "块编号", True)
    bypass("ikq", "index", L - 361, "Qᵢ")
    op("exact", L, 6, "因果 Softmax 与 V 加权和", "a")
    fork("selected", "exact")
    bypass("rope", "exact", L + 370, "Q")
    chain(
        L,
        5,
        [("cat", "拼接", "m"), ("out", "输出投影", "p", "24576"), ("result", "返回注意力残差加法", "t", "H")],
    )
    edge("exact", "cat", "128 × 192")
    note(L, 1, "巧思 A    K 用全部 256 维，V 仅取 192 个非旋转维度。", 740, 20)
    note(L, 2, "巧思 B    压缩只影响找块，主分支仍按原始 token 计算。", 745, 19)
    panel(L, 14, "MiniMax ViT    /    约 631M    ·    详见图 02", "vision", teal)
    op("img", a, 25, "静态图复制为两帧", "t")
    op("video", b, 25, "视频逐对取帧", "t")
    chain(
        L,
        24,
        [
            ("pair", "分辨率对齐至 28 的倍数", "t"),
            ("patch", "时空分块与线性投影", "p", "2 × 14 × 14 × 3"),
            ("vt", "段内视觉序列", "t", "P × dᵥ"),
            ("att", "Pre-LN 与 3D RoPE 注意力", "a", "P × dᵥ"),
            ("va", "+", "m"),
            ("mlp", "Pre-LN 与 GELU FFN", "e"),
            ("vb", "+", "m"),
            ("patchproj", "逐 patch 投影 MLP", "p", "P × dᵥ"),
            ("merge", "2 × 2 合并与 MLP", "p", "4 × 7168"),
            ("z", "Z   /   视觉向量", "t", "P/4 × 7168"),
        ],
    )
    fork("img", "pair")
    fork("video", "pair")
    frame(L, 17.55, 21.5, 32)
    bypass("vt", "va", L - 289)
    bypass("va", "vb", L + 289)
    edge("z", "mix", "Z", (1, 0.5, 0, 0.5), [(L + 396, Y(15)), (L + 396, Y(23))])
    panel(R, 0, "MoE    /    后 64 层    ·    详见图 02", "moe", teal)
    chain(R, 14, [("f", "前馈输入 F", "t"), ("logit", "路由投影", "p", "H"), ("s", "Sigmoid", "m", "384")])
    u, v = R - 162, R + 162
    chain(u, 11, [("textchoice", "文本  /  s + b", "k"), ("tk", "Token Choice", "i", "每 token 选 4 个专家")])
    chain(v, 11, [("ec", "视觉  /  分连续块", "k"), ("vk", "Expert Choice", "i", "每专家选 c 个位置")])
    fork("s", "textchoice")
    fork("s", "ec")
    op("pairs", R, 9, "已选 token–专家配对", "i")
    fork("tk", "pairs")
    fork("vk", "pairs")
    op("weights", u, 8, "按原始 s 归一化 × γ", "n")
    op("dispatch", v, 8, "分发至路由专家", "e")
    fork("pairs", "weights")
    fork("pairs", "dispatch")
    bypass("s", "weights", R - 309)
    bypass("f", "dispatch", R + 366)
    chain(v, 7, [("ffn", "SwiGLU", "e"), ("return", "按 token 还原", "t", "Nₑ × 7168")])
    edge("dispatch", "ffn", "中间维 5120")
    op("product", R, 5, "×", "m")
    edge("weights", "product", "g", (0.5, 0, 0, 0.5), [(u, Y(5))])
    edge("return", "product", "", (0.5, 0, 1, 0.5), [(v, Y(5))])
    op("sum", R, 4, "按 token 求和", "m")
    edge("product", "sum")
    op("shared", R - 204, 3, "共享专家 × 1", "e")
    bypass("f", "shared", R - 370)
    op("combine", R, 3, "+", "m")
    side("shared", "combine")
    edge("sum", "combine")
    op("y", R, 2, "Y   /   返回前馈残差加法", "t")
    edge("combine", "y", "H")
    note(R, 1, "巧思 C    选择方向随模态改变，共享专家覆盖所有 token。", 755, 19)
    panel(R, 15, "跨层索引    /    以第 5 层为例", "time")
    chain(
        u,
        25,
        [
            ("l3", "第 3 层注意力", "a"),
            ("post", "注意力残差相加", "m"),
            ("d3", "第 3 层稠密 FFN 与残差", "e"),
            ("l4", "第 4 层完整计算", "t"),
            ("l5", "第 5 层主分支", "a"),
            ("m5", "第 5 层 MoE 与残差", "e"),
        ],
    )
    chain(
        v,
        23,
        [("i5", "新 3   第 5 层索引器", "i"), ("pick", "得到块编号", "i"), ("load", "选中 KV 就绪", "c")],
    )
    fork("post", "i5", ctrl=True)
    side("load", "l5", "KV", True)
    note(R, 16.35, "新 3    注意力之后、前馈之前取值，索引计算可以提前。", 740, 20)
    note(
        R,
        17.65,
        "第 5 层用自己的参数读取第 3 层残差状态。\n主分支仍等到第 4 层结束，再从当前输入生成 Q、KV。",
    )
    note(
        R,
        19,
        "Sₜ 为文本长度，P 为视觉段 patch 数，dᵥ 为视觉宽度。\nNₑ 为单个专家收到的 token 数，c 的计算见图 02。",
    )
    finish()


overview()
(OUT / "evidence.md").write_text(
    "# 图元证据与定位\n\n来源编号对应 [sources.json](sources.json)。公式的矩阵展开与维度乘积为推导，图中同名端口只引用一次计算。\n\n"
    + "\n".join(back)
)
