"""Create a reusable, explicitly unreviewed model architecture study workspace."""
import copy
import json
from pathlib import Path

CHECKS={
    'identity_and_sources':'Target/baseline identity, pinned revisions, source IDs, hashes, observed failures.',
    'checkpoint_parameters':'Actual checkpoint values; text/vision scopes; class defaults and rounding kept separate.',
    'layer_schedule':'Exact main/auxiliary counts and 0-based versus 1-based numbering.',
    'attention_and_gates':'Q/K/V, recurrent controls, output gates, normalization and positional operations.',
    'cache_and_visibility':'KV/index/state buffers, prefill/decode writes, causal masks, top-k reads versus storage.',
    'moe_residual_vision_auxiliary':'Routed/shared experts, latent paths, weight placement, residuals, vision, MTP.',
    'version_diff':'Source-reviewed structural additions/removals versus parameter/config-only changes.',
    'software_hardware_scope':'Introduced/inherited/backend-specific optimizations; weight/activation/cache precision.',
    'visual_expression':'Short operator labels, readable type hierarchy, adjacent panels, tensor-state insets.',
    'routing_and_layout':'Aligned straight edges first; required branches preserved; actual renderer checks.',
    'native_delivery':'Direct draw.io→PNG export, paired manifests and detailed-page consistency.',
    'mechanism_review':'对照同系列前代和架构索引，逐条说明来源、旧路径、新路径与变化类别。',
    'detail_decision':'核心新增、复杂路径、用户点名的机制必须专项展开，其他记录沿用理由。',
    'design_tips':'逐项核对巧思字母、图中位置、约束、做法、收益、代价和证据，无则说明。',
    'semantic_paths':'逐图核对真实边、重复框、残差、分支、跨图接口、维度与边界条件，附验证记录。',
    'two_level_views':'Deliver overview plus operator_expansion, each native XML/PNG pair; preserve critical edges, residuals and view mappings.',
    'delivery_summary':'Brief overall composition/dataflow and module roles; total/active parameters with component scope, source and uncertainty.',
    'validation_and_sync':'Relevant checks, honest limitations, user-authorized branch commit/push.'
}

# Defaults for future studies, not evidence that a diagram has been reviewed.
DRAWING_RULES={
    '01_repetition':'完整重复结构用无填充矩形包围，左上角×N；非重复部分在框外；不使用Repeat计算算子。',
    '02_edge_dimensions':'输入输出形状标在对应原生计算连线上，覆盖投影、拆分、拼接、reshape、缓存及路由。',
    '03_dimension_symbols':'定义B/S/T/K等符号及轴顺序，区分查询长度、含缓存KV长度、读取数量和存储容量。',
    '04_compact_spacing':'算子与模块紧凑排列，缩短空白线段；保留可读字体，不靠缩字压缩。',
    '05_operator_sizing':'按名称、视觉复杂度与接口选择框尺寸，主链居中、并行分支对齐，避免机械等宽等高。',
    '06_background':'白色画布，分组无填充；同功能算子同色、不同功能异色，默认不加图例；XML样式属性去重。',
    '07_routing':'优先直线，其次单直角，必要时避让；保留全部计算边和分支。',
    '08_flow':'默认自下而上推理，输入在下、输出在上；残差、门控与并行分支方向清晰。',
    '09_implementation_views':'明确所画实现视图，未吸收MLA与吸收式MQA等不可混接，注明后端及等价核验边界。',
    '10_version_evidence':'先核对官方配置、实现及权重资料，区分架构变化、后训练、量化配置与存储精度。',
    '11_native_pair':'先生成原生可编辑draw.io，再直接导出同名PNG；同步更新layout/export并verify-png。',
    '12_layout_compatibility':'原生测量文字溢出、标签重叠、穿框与对齐，缩略/放大检查；不冒称已实测导入。',
}

def create_study(manifest,out,baseline=None):
    """Scaffold review records, never approve facts or overwrite existing work."""
    out=Path(out)
    model=manifest['model']
    review=dict(version=1,model=model,requested_revision=manifest.get('revision'),
      status='pending',workflow='tools/model_architecture/WORKFLOW.md',
      baseline=None if baseline is None else dict(model=baseline['model'],requested_revision=baseline.get('revision')),
      source_policy=dict(pin_revisions=True,unique_source_ids=True,execute_remote_code=False,download_full_weights=False),
      architecture=dict(main_layers=None,auxiliary_layers=None,layer_numbering=None,attention_paths=[],cache_contracts=[],unresolved=[]),
      version_diff=dict(themes=dict(added='red',removed='green',parameter_changed='yellow',unchanged='neutral'),
                        additions=[],removals=[],parameter_changes=[],baseline_clarifications=[]),
      parameter_summary=dict(total=None,total_scope=None,active_prefill=None,active_decode=None,components=[],source=None,verification_scope='pending'),
      design_review=dict(comparison=None, mechanisms=[], tips=[], no_tips_reason=None),
      optimization_claims=[],
      claim_fields=['claim','classification: introduced/inherited/backend_specific/unverified','source_id','locator','applicable_backend_or_hardware','measurement_scope'],
      presentation=dict(style_reference=dict(model='GLM-5.3',commit='d8dc8ea',diagram='models/glm_5_3/glm_5_3_architecture.drawio'),
                        layout='compact central backbone; flanking detail panels; integrate relevant insets into available panel space',
                        show_color_legend=False,
                        flow='bottom-up',labels='operator + necessary dimensions; typically 1–2 lines',
                        node_sizing='operator visual complexity + name/dimensions + branch interfaces; preserve lane centers',
                        repetition='unfilled rectangle around complete repeated unit; ×N in upper-left; nonrepeated operators outside',
                        edge_dimensions='native edge labels on actual computational connections; no standalone dimension panel',
                        dimension_symbols=dict(B='batch',S='current query length',T='KV length including cache',K='selected positions; model-specific'),
                        spacing='compact; preserve readable fonts and operator sizes; measure collisions',
                        background='#ffffff',group_fill='none',module_colors='function-specific palette; same role across panels uses same color; omit legend by default; version-diff colors have separate meanings',
                        parameter_notes='important checkpoint config values in clear module whitespace; retain source paths; do not obscure flow',
                        implementation_view=None,
                        routing_priority=['straight_if_clear','one_bend_if_clear','necessary_detour'],
                        long_notes='description / evidence / README',native_png_source='drawio'),
      drawing_policy=dict(version=1,document='tools/model_architecture/DRAWING_RULES.md',rule_ids=list(DRAWING_RULES)),
      checks={key:dict(status='pending',question=value,evidence=[],notes='') for key,value in
              {**CHECKS,**{'drawing_'+key:value for key,value in DRAWING_RULES.items()}}.items()},
      delivery=dict(required_views=['overview','operator_expansion'],
                    views={name:dict(graph=None,drawio=None,png=None,export_manifest=None,layout_report=None,paths=[],status='pending') for name in ['overview','operator_expansion']},
                    graph=None,drawio=None,png=None,export_manifest=None,layout_report=None,authorized_branch=None),
      limitations=['Scaffold only: no sources collected, topology reviewed, renderer run or model inference executed.'])
    lines=['# '+model+' 架构审阅记录','',
           '先阅读仓库工具目录的 `WORKFLOW.md`。此文件是待填写模板，不表示资料已收集或结构已核实。','',
           '## 模型和来源','',
           '- 目标模型／变体：'+model,
           '- 已核对固定 revision：待填写（请求值：'+str(manifest.get('revision'))+'）',
           '- 基线模型／固定 revision：'+('无' if baseline is None else baseline['model']+' / '+str(baseline.get('revision'))),
           '- 来源获取、哈希、失败／未公开内容：待填写','',
           '## 结构审阅','']
    for key,text in CHECKS.items():lines.append('- [ ] `'+key+'`：'+text)
    lines.extend(['','## 绘图规则（12项，逐项审阅）','',
                  '详见工具目录 `DRAWING_RULES.md`。默认值不是已通过的检查；不适用项须说明原因。',''])
    for key,text in DRAWING_RULES.items():lines.append('- [ ] `drawing_'+key+'`：'+text)
    lines.extend(['','## 主要计算与状态','',
       '| 模块 | 输入／分支 | 算子顺序 | 状态写入／读取 | 来源及定位 | 未确认项 |',
       '| --- | --- | --- | --- | --- | --- |',
       '| 待审阅 | | | | | |','',
       '## 模型版本差异','',
       '| 旧内容 | 新内容 | 红新增／绿退役／黄参数／中性澄清 | 来源 | 是否接入当前推理 |',
       '| --- | --- | --- | --- | --- |','| 待审阅 | | | | |','',
       '## 专项图决策与巧思（WORKFLOW §12）','',
       '- 前代与库内近似机制：待查。按实际计算路径判断，记录未确认项。',
       '| 模块 | 核心新增／复杂／点名 | 专项视图或沿用理由 | 关键节点路径与接口 |',
       '|---|---|---|---|','| 待审阅 | | | |','',
       '| 巧思字母 | 视图与节点 | 约束 → 做法 → 收益 | 代价或适用条件 | 证据 |',
       '|---|---|---|---|---|','| 待审阅 | | | | |','',
       '## 训练与软硬协同声明','',
       '| 声明 | 新增／沿用／后端实现／待核实 | 来源 | 适用硬件和后端 | 实测或资料声明 |',
       '| --- | --- | --- | --- | --- |','| 待审阅 | | | | |','',
       '## 架构与参数简介','',
       '- 整体构成／输入输出数据流：待填写。',
       '- 主要模块作用：待填写。',
       '- 总参数量／单位／包含组件／来源：待核对。',
       '- 每token激活参数（prefill／decode）：待核对。',
       '- 未公开或未独立核验的范围：待填写，不能用存储元素数冒充逻辑参数量。','',
       '## 交付','',
       '- 架构总览图 overview：允许适度合并；原生draw.io /同源PNG /layout /export待生成。',
       '- 算子展开图 operator_expansion：关键算子独立、顺序／分支／残差完整；独立配对文件待生成。',
       '- 两图模块映射与参数口径一致；按触发条件增加独立专项图。填写 review.json 后运行 verify-study，另附模型语义检查。',
       '- GPU推理、数值等价、完整权重形状与飞书导入：未执行，不得声称通过。',
       '- 用户已授权的提交分支：待按会话填写。',''])
    files={
      'sources.json':json.dumps(copy.deepcopy(manifest),ensure_ascii=False,indent=2)+'\n',
      'review.json':json.dumps(review,ensure_ascii=False,indent=2)+'\n',
      'architecture_review.md':'\n'.join(lines),
    }
    if baseline is not None:files['baseline.sources.json']=json.dumps(copy.deepcopy(baseline),ensure_ascii=False,indent=2)+'\n'
    # Validate all output destinations before creating anything.
    for name in files:
        dest=out/name
        if dest.exists() or dest.is_symlink():raise FileExistsError('Refusing to overwrite study file: '+str(dest))
    out.mkdir(parents=True,exist_ok=True)
    for name,content in files.items():
        with (out/name).open('x',encoding='utf-8') as f:f.write(content)
    return [str(out/name) for name in files]
