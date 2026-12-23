# 图元证据与定位

来源编号对应 [sources.json](sources.json)。公式的矩阵展开与维度乘积为推导，图中同名端口只引用一次计算。

## MiniMax-M4    /    MSA2     ·     从提前选块到精确注意力

| 节点 | 操作 | 依据 |
|---|---|---|
| m4_title | MiniMax-M4    /    MSA2     ·     从提前选块到精确注意力 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_subtitle | 03     算子专项图      /      左 → 中传递压缩索引键     ·     中 → 右传递块编号     ·     虚线表示选择或调度依赖     ·     每列自下而上 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_foot | B 批量    ·    S 当前查询长度    ·    T 含历史的 KV 长度    ·    H = [B,S,7168]    ·    局部形状省略公共前缀轴    /    MiniMax-M4 Technical Report §§2, 4.2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_panel3 | 01    Index K    /    学习式窗口压缩 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note4 | 新 2    每 4 个索引键只保留一个代表向量 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note5 | 巧思 B    可学习探针只在窗口内部做 Softmax。 / 主分支的 K 和 V 不经过这一步。 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_xi | 索引输入 Xᵢ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_ik | Linear Kᵢ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_ikn | 逐头 Norm | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_ikr | RoPE 64 维  +  直通 64 维 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_win | 同文档、不重叠的四元窗口 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_dot | 窗口键与探针点积 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_scaled | ÷ √128 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_sm | Softmax  /  窗口轴 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_mul | × | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_reduce | 沿窗口求和 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_pool | 新 2    压缩键 K̄ᵢ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_icache | 写入索引缓存 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_read | 按 16 个原始位置分块 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_bank | 候选窗口键 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_probe | 逐层探针 q̂ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note21 | D 为候选块数。形状按完整块表示，尾块按有效位置处理。 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_panel22 | 02    Index Q    /    多头打分与块选择 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_isrc | 前馈前状态或本层输入 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_inorm | 第 n 层 RMSNorm | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_in | 索引输入 Xᵢ | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_iq | Linear Qᵢ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_iqview | 拆分索引头 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_iqn | 逐头 Norm | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_iqr | RoPE 64 维  +  直通 64 维 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_iqready | 索引查询 Qᵢ | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note31 | 16 个头共用索引键 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_score | Qᵢ K̄ᵢᵀ  /  √128 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_maxw | Max  /  每块 4 个窗口 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_maxh | Max  /  16 个索引头 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_rank | 每个候选块一个分数 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_allow | 限制可见候选块 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_force | 保留首块与局部块 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_pick | 其余按分数补齐 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_ids | Aᵢ  /  共享块编号 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note40 | 选择规则 ↓ / K ≤ 128 个块 / 强制块计入预算 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_note41 | 只提前索引。主分支和索引分支复用第 n 层 RMSNorm 参数。 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_panel42 | 03    Shared KV    /    原始 token 精确注意力 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_x | 当前层输入 xₙ | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_norm | RMSNorm | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_q | Q 投影 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_qh | 拆分 128 头 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_qn | 逐头 Norm | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_qr | 64 维 RoPE  +  192 维直通 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_ready | Q | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_kv | KV 投影 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_kn | K Norm | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_kr | 64 维 RoPE  +  192 维直通 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_write | 新 1   写入共享 KV | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_kvstore | 主缓存 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_gather | Gather  /  读所选块 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_key | K  /  全部通道 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_val | V  /  非旋转部分 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_qk | Q Kᵀ  /  √256 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_mask | 因果掩码  j ≤ i | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_prob | Softmax  /  token 轴 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_pv | P V | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_cat | 拼接 128 个头 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_wo | 输出投影   →   H | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_note64 | 巧思 A   V 不做逆旋转 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_note65 | M ≤ 2048 为取回的位置数，Softmax 只覆盖因果可见位置。 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_panel66 | 04    Lookahead    /    状态来自哪里 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_before | 第 n−2 层输入 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_prev | MSA2 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_post | + | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_tap | 新 3   n ≥ 3 在前馈前取出残差状态 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_choice | 按层取源 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_resin | 送至上方索引分支的 RMSNorm | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_same | n ≤ 2 用 xₙ | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_note74 | 层号从 1 开始。训练时对取出的状态停止梯度传播。 | msa §3.3.1 Eq.14 · stopgrad |
| m4_panel75 | 05    解码时序    /    可选 KV 卸载 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t0 | n−2 注意力结束 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t1 | n−2 前馈 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t2 | n−1 注意力 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t3 | n−1 前馈 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t4 | n 层进入主分支 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_t5 | n 层稀疏注意力 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_dispatch | n 层索引打分 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_select | 选择历史块 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_prefetch | 缺失块异步预取 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_wait | KV 就绪 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_note86 | 并行次序示意，非等比例耗时。常驻块无需回读 SSD。 | msa §3.3 Fig.4 · optional offloaded decode |
| m4_panel87 | 06    M3 → M4    /    选择粒度与成本 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note88 | 旧   GQA 分组独立选块    ·    每组 16 块 × 128 个位置 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note89 | 参数   16 × 128 → 128 × 16    /    总预算仍为 2048 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note90 | 新 1   128 个 Q 头共享同一份块列表与单头 KV | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note91 | 新 2   先压缩索引键，再对窗口和头取最大值 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note92 | 新 3   改变索引输入来源，给 KV 预取留出两层时间 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |
| m4_note93 | 每 token 每层的主 KV 容量相对 M3 降到 1/4。 / 索引键的 4 倍压缩另计，两者不能相乘。 | msa §2.1–2.2 · MSA to MSA2 / m4 §2.1 Eq.1–6 |

## MiniMax-M4    /    算子展开     ·     视觉编码、残差与专家路由

| 节点 | 操作 | 依据 |
|---|---|---|
| m4_title | MiniMax-M4    /    算子展开     ·     视觉编码、残差与专家路由 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_subtitle | 02     逻辑计算图     /     视觉向量 → 中栏输入     ·     F / Y 是右栏前馈输入与返回端口     ·     MSA2 对应图 03     ·     层号从 1 开始 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_foot | B 批量    ·    S 当前查询长度    ·    T 含历史的 KV 长度    ·    H = [B,S,7168]    ·    局部形状省略公共前缀轴    /    MiniMax-M4 Technical Report §§2, 4.2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_panel3 | 01    MiniMax ViT    /    视觉特征与投影 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_group4count | ×32 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_pixels | 图像或采样视频帧 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_resize | 宽高调整至 28 的倍数 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_pair | 每两帧一组  /  静态图复制 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_patch | 分割时空 patch | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_flat | Flatten | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_embed | 无偏置 Linear | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_pack | 按视觉段打包 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_v | 视觉残差流 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_ln | LayerNorm | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vQ | Linear Q | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_rotQ | 3D RoPE | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vK | Linear K | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_rotK | 3D RoPE | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vV | Linear V | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_sim | Q Kᵀ  /  √80 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_scope | 同段双向掩码 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vs | Softmax | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_av | × | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vo | 拼头与输出投影 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_va | + | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vl | LayerNorm | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_fc1 | Linear | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_gelu | GELU | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_fc2 | Linear | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vb | + | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_proj | 逐 patch GELU MLP | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_group | 2 × 2 空间邻域 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_concat | Concat  /  通道轴 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_merge | GELU 合并 MLP | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_visual | 视觉端口 Z | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_note36 | t / h / w 各 26 维 / 另 2 维直通 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_note37 | dᵥ 为视觉宽度 / P 为段内 patch 数 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_note38 | 段内最多 4 对帧 / 跨段不互看 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_panel39 | 02    Decoder    /    注意力与前馈残差 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_group40count | ×68 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_tok | 词嵌入与视觉 Z 按位置交错 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_state | 第 n 层输入 xₙ | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_norm | RMSNorm | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_main | Q 与共享 KV 投影、归一化及 RoPE | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_attn | MSA2  /  所选位置的精确注意力 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_cat | 拼接各头 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_projout | 输出投影 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_add1 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_ff | 前馈入口 F | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_d | Dense  /  1–4 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_m | MoE  /  5–68 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_choose | 取当前层的输出 Y | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_add2 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_next | 下一层残差流 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_head | LM Head | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_logits | 词表 logits | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_ctrl | Aᵢ | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_note59 | 第 n 层的 Aᵢ 由图 03 生成。首两层不提前索引。 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_panel60 | 03    单个路由专家    /    SwiGLU | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_dispatch | 按专家编号分发输入 F | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_gate | Gate 投影 | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_up | Up 投影 | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_act | SiLU | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_product | × | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_down | Down 投影 | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_eo | 专家输出 Eₑ | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_scatter | 按 token 还原顺序 | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_note69 | Nₑ 是分给专家 e 的 token 数。 / 输入宽度 7168，两个并行投影各自输出 5120 维。 | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_panel70 | 04    MoE    /    按模态选择与合并 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_f | 前馈输入 F | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_route | Router Linear | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_sig | Sigmoid | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_s | 无偏置亲和分数 s | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_text | 文本 token | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_bias | 加路由偏置 b | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_tk | Top-4  /  专家轴 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_list | 入选专家编号 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_image | 连续视觉块 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_block | 按专家分列 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_ec | Top-c  /  token 轴 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_rev | 按 token 反查专家 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_pairs | 有效的 token–专家配对 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_raw | 读取原始 s | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_renorm | 对每个 token 的已选专家归一化 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_scale | 乘路由尺度 γ | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_g | 稀疏权重 g | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_selected | 分发 F 至所选专家 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_experts | SwiGLU  /  见左栏 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_out | 还原 Eₑ | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_weighted | × | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_reduce | 按 token 求和 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_share | 共享专家 × 1 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_plus | + | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_y | 返回前馈输出 Y | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note96 | 巧思 C    文本选专家，视觉由专家选择 token | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note97 | 文本选择看 s + b，混合权重只读 s。 / 训练时只有文本负载更新偏置，视觉不参与。 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note98 | 视觉块含 L 个连续视觉 token，每个专家的容量为 / c = min(⌈4L / 384⌉, L)。单个视觉 token 的专家数可变。 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note99 | 两种模态都在专家轴归一化 / gᵢₑ = γ sᵢₑ / Σ sᵢₑ′    ·    求和仅覆盖当前入选专家 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note100 | 384 个路由专家 / 共享专家独立执行 / 中间维度均为 5120 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |

## MiniMax-M4    /    原生多模态 MoE     ·     架构总览

| 节点 | 操作 | 依据 |
|---|---|---|
| m4_title | MiniMax-M4    /    原生多模态 MoE     ·     架构总览 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_subtitle | 01     2.74T 总参数     /     66B 每 token 激活     /     1M 上下文     /     68 层     /     7168 隐藏维度     ·     官方报告口径 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_foot | B 批量    ·    S 当前查询长度    ·    T 含历史的 KV 长度    ·    H = [B,S,7168]    ·    局部形状省略公共前缀轴    /    MiniMax-M4 Technical Report §§2, 4.2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_panel3 | 语言主干    /    68 层，按索引与前馈划分 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_text | 文本 token | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_emb | 词嵌入 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_mix | 按原序交错视觉与文本向量 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_x | 输入残差流 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_group8count | ×2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_note10 | 层 1–2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_att0 | MSA2  /  本层输入 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_res0 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_ff0 | 稠密 FFN | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_out0 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_stream0 | 层 1–2 输出 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_note16 | 索引输入切换 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_group17count | ×2 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_note19 | 层 3–4 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_att1 | MSA2  /  提前两层 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_res1 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_ff1 | 稠密 FFN | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_out1 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_stream1 | 层 3–4 输出 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_note25 | 前馈切换 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_group26count | ×64 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_note28 | 层 5–68 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_att2 | MSA2  /  提前两层 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_res2 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_ff2 | MoE | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_out2 | + | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_final | 最终隐藏状态 | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_head | LM Head | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_logits | 词表 logits | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_sample | 下一 token | m4 Fig.3, §4.2 · decoder and layer ranges |
| m4_panel37 | MSA2    /    全部 68 层    ·    详见图 03 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_ix | 取索引源 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_inorm | RMSNorm | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_ikq | 索引 Q / K | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_compress | 新 2   仅压缩索引键 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_index | 点积与跨头、跨窗 Max | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_choose | 首块与局部块必选 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_blocks | Top-128 块 | m4 §2.1 Eq.3–5 · compressed multi-head indexer |
| m4_local | 当前层输入 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_norm | RMSNorm | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_proj | Q / KV 投影 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_rope | 逐头 Norm 与部分 RoPE | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_kv | 新 1   单向量 KV 缓存 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_available | 历史与当前 KV | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_selected | Gather | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_exact | 因果 Softmax 与 V 加权和 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_cat | 拼接 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_out | 输出投影 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_result | 返回注意力残差加法 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_note56 | 巧思 A    K 用全部 256 维，V 仅取 192 个非旋转维度。 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_note57 | 巧思 B    压缩只影响找块，主分支仍按原始 token 计算。 | m4 §2.1 Eq.1–2, §4.2 · shared KV attention |
| m4_panel58 | MiniMax ViT    /    约 631M    ·    详见图 02 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_img | 静态图复制为两帧 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_video | 视频逐对取帧 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_pair | 分辨率对齐至 28 的倍数 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_patch | 时空分块与线性投影 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vt | 段内视觉序列 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_att | Pre-LN 与 3D RoPE 注意力 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_va | + | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_mlp | Pre-LN 与 GELU FFN | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_vb | + | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_patchproj | 逐 patch 投影 MLP | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_merge | 2 × 2 合并与 MLP | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_z | Z   /   视觉向量 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_group71count | ×32 | m4 §2.2 Fig.4, Eq.7–8 · ViT and projector |
| m4_panel73 | MoE    /    后 64 层    ·    详见图 02 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_f | 前馈输入 F | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_logit | 路由投影 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_s | Sigmoid | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_textchoice | 文本  /  s + b | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_tk | Token Choice | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_ec | 视觉  /  分连续块 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_vk | Expert Choice | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_pairs | 已选 token–专家配对 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_weights | 按原始 s 归一化 × γ | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_dispatch | 分发至路由专家 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_ffn | SwiGLU | m4 SwiGLU routed expert FLOP analysis, §4.2 |
| m4_return | 按 token 还原 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_product | × | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_sum | 按 token 求和 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_shared | 共享专家 × 1 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_combine | + | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_y | Y   /   返回前馈残差加法 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_note91 | 巧思 C    选择方向随模态改变，共享专家覆盖所有 token。 | m4 Fig.3, §2.4.1 Eq.9–10, §4.2 · routing |
| m4_panel92 | 跨层索引    /    以第 5 层为例 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_l3 | 第 3 层注意力 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_post | 注意力残差相加 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_d3 | 第 3 层稠密 FFN 与残差 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_l4 | 第 4 层完整计算 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_l5 | 第 5 层主分支 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_m5 | 第 5 层 MoE 与残差 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_i5 | 新 3   第 5 层索引器 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_pick | 得到块编号 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_load | 选中 KV 就绪 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_note102 | 新 3    注意力之后、前馈之前取值，索引计算可以提前。 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_note103 | 第 5 层用自己的参数读取第 3 层残差状态。 / 主分支仍等到第 4 层结束，再从当前输入生成 Q、KV。 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
| m4_note104 | Sₜ 为文本长度，P 为视觉段 patch 数，dᵥ 为视觉宽度。 / Nₑ 为单个专家收到的 token 数，c 的计算见图 02。 | m4 Eq.6, Fig.3 · pre-FFN lookahead |
