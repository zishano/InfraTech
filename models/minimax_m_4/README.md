# MiniMax-M4 模型架构

MiniMax-M4 是原生多模态混合专家模型，总参数量 2.74T，每个 token 激活约 66B 参数，上下文窗口为 1M tokens。

## 先看相对 M3 的变化

| 标记 | M3 的 MSA → M4 的 MSA2 | 影响 |
|---|---|---|
| 1 | GQA 分组独立选块 → 128 个查询头共用一组块编号与一个 KV 向量 | 官方报告的每 token 每层 KV 缓存降至原来的 1/4。块大小从 128 降至 16。 |
| 2 | 逐个索引键打分 → 4 个键经可学习 Softmax 池化合成 1 个，再跨头、跨窗口取最大值 | 索引键缓存与打分开销约为原来的 1/4。主分支保留原始 token。 |
| 3 | 本层开始选块 → 提前两层启动索引 | 可将打分和 KV 预取与前面层的计算重叠。SSD 卸载属于部署选择。 |

双分支沿用 MSA。字母标注值得关注的技巧，不主张它们均为 M4 首创。A 让 V 避开旋转维度，B 让不同模态采用不同的路由方向，C 让图像和视频共用时空分块。

## 架构总览

[可编辑 draw.io](minimax_m_4_architecture.drawio) · [高清 PNG](minimax_m_4_architecture.png) · [架构设计索引](../architecture_catalog/)

![M4 总览与 M3 对照](minimax_m_4_architecture.png)

## 算子展开

[可编辑 draw.io](minimax_m_4_expanded.drawio) · [高清 PNG](minimax_m_4_expanded.png)

![MSA2 双分支和 MoE 残差路径](minimax_m_4_expanded.png)

## 读图说明

- **视觉输入**。图像复制成一对，视频按相邻两帧分组。32 层 ViT 在每个视觉片段内做双向注意力。输出经过投影后，每个 2 × 2 空间窗口合并成一个视觉 token。
- **解码器**。按图中从 1 开始的层号，第 3 层开始提前索引，第 5 层开始使用 MoE。例如第 5 层的索引器读取第 3 层注意力之后、前馈之前的残差状态，主分支仍读取第 5 层输入。这样可以在中间层计算期间预取所选 KV 块。
- **MSA2**。索引器每 4 个 token 池化出一个索引键，每 16 个 token 构成一个块。检索预算为 2,048 个 token，折合 128 块。128 个查询头共用选块结果，在选中块内对因果掩码允许的原始 token 做注意力计算。
- **专家路由**。共享专家处理所有 token。文本 token 从 384 个路由专家中选 4 个。视觉输入则按块处理，每个专家在块内挑选 token，因此单个视觉 token 的路由专家数量可以变化。

## 官方资料

- [MiniMax-M4 技术报告](https://github.com/MiniMax-AI/MiniMax-M4/blob/d9eb072eccf724f68ad96c53d0a57cd887d4843c/docs/MiniMax_M4_Technical_Report.pdf) 第 2 节、图 3–4、第 4.2 节及路由训练说明
- [MSA2 论文](https://github.com/MiniMax-AI/MSA/blob/3418b9cf6811c501b75efb6a399c42713d65a8f8/docs/MiniMax_Sparse_Attention_v2.pdf) 第 2 节和第 3.3 节

参数采用官方报告口径，未独立清点权重或实测推理。图为逻辑计算视图，主干前馈归一化按报告示意，未核验具体部署的融合顺序。运行 `python rebuild.py` 重建两份 XML，再按[绘图规范](../../tools/model_architecture/DRAWING_RULES.md)导出并验证。

早期简图留作对照（无改动标记） · [SVG](minimax_m_4_architecture.svg) · [JPG](minimax_m_4_architecture.jpg)
