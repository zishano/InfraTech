"""Generate native diagrams from the report sections cited in README."""
import sys
from pathlib import Path

out = Path(__file__).resolve().parent
sys.path.insert(0, str(out.parents[1] / "tools/model_architecture"))
from model_architecture import drawio

colors = dict(main='#dbeafe', vision='#ccf4e8', expert='#ede5ff', new='#ffe0e0',
              config='#fff0ba', old='#d9f7da', note='none', frame='none')


def node(key, x, y, label, w=280, role='main', h=60, font=20):
    border = dict(frame='#7891ac', note='none', new='#cb3544', old='#45955a',
                  config='#d2a424').get(role, '#7192ae')
    ink = '#a31428' if role == 'new' else '#153753'
    style = (f'rounded={int(role!="frame")};arcSize=12;html=0;whiteSpace=wrap;'
             f'fontFamily=Arial;fontSize={font};fontColor={ink};align=center;'
             f'verticalAlign=middle;fillColor={colors[role]};strokeColor={border};'
             f'fontStyle={int(font>=20)};strokeWidth=1.5;')
    g['nodes'].append(dict(id=key, label=label, box=[x-w/2,y-h/2,w,h],style=style,
                           kind='decoration' if role in ('note','frame') else 'operation'))


def edge(a,b,label='',ports=(.5,0,.5,1),points=()):
    g['edges'].append(dict(id=a+'_'+b,source=a,target=b,routing='straight',
                           label=label,ports=ports,points=points,label_font_size=16))


def chain(*names):
    for a,b in zip(names,names[1:]):
        edge(a,b)


def start(title):
    global g
    g=dict(version=1,title=title,width=1800,height=1450,background='#ffffff',nodes=[],edges=[])
    node('title',900,50,title,1750,'note',76,34)
    node('dims',900,1410,'B 批量   ·   S 查询长度   ·   T 含历史的序列长度   ·   H = [B,S,7168]   ·   图中形状省略部分批量与序列轴，均为逻辑维度',1740,'note',54,18)


start('MiniMax-M4    /    架构总览                     2.74T 总参数    ·    66B 每 token 激活    ·    1M 上下文')
node('repeat',900,675,'',490,'frame',660)
node('count',758,380,'×68',140,'note')
node('text',900,1310,'文本 token',210)
node('embed',900,1190,'词嵌入',210)
node('mix',900,1080,'按输入顺序交错排列',300)
chain('text','embed','mix')
node('att',900,910,'MSA2   /   索引与主分支',340)
node('a',900,780,'＋',60)
node('ff',900,645,'第 1–4 层  Dense FFN\n第 5–68 层  MoE',330,'expert',86)
node('b',900,485,'＋',60)
node('head',900,255,'输出头',200)
node('logits',900,135,'下一 token 的 logits',300)
edge('mix','att','H')
chain('att','a','ff','b')
edge('mix','a','',(1,.5,1,.5),[(1100,1080),(1100,780)])
edge('a','b','',(0,.5,0,.5),[(700,780),(700,485)])
edge('b','head','H')
edge('head','logits')
node('vi',310,1310,'图像或视频帧',240,'vision')
node('patch',310,1190,'2 × 14 × 14 时空分块',310,'vision')
node('vit',310,1080,'32 层 ViT   ·   3D RoPE',320,'vision')
node('merge',310,950,'投影 MLP → 2 × 2 合并 MLP',420,'vision')
chain('vi','patch','vit','merge')
edge('merge','mix','视觉向量 · 7168',(1,.5,0,.5),[(585,950),(585,1080)])
node('compare',310,143,'M3 的 MSA → M4 的 MSA2',565,'note',65,25)
node('old',310,250,'旧路径   /   GQA 各组独立选块',490,'old')
node('kv',310,366,'新 1.   128 个查询头共用一份 KV 和选块结果',560,'new')
node('impact',310,440,'每层每 token 的 KV 缓存降至 M3 的 1/4',540,'note',55,18)
node('size',310,536,'块大小    128 → 16 tokens',415,'config')
node('index',310,646,'新 2.   4 个索引键池化为 1 个',490,'new')
node('detail',310,744,'只压缩索引。主分支仍读取选中块内的原始 token。',590,'note',75,18)
node('look',1470,144,'新 3.   提前两层选块',450,'new')
node('timeline',1470,272,'第 3 层注意力结束后，启动第 5 层索引。\n第 3 层前馈和第 4 层计算期间可预取 KV。\n第 1、2 层直接读取本层输入。',560,'note',155,19)
node('tip',1470,454,'技巧 A   /   K 和 V 共用 256 维缓存',510,'note',70,23)
node('rope',1470,550,'K 使用全部 256 维。V 只取未旋转的 192 维，\n省去逆旋转，减少低精度舍入误差。',570,'note',100,19)
node('route',1470,738,'技巧 B   /   文本与视觉的选择方向相反',580,'note',70,23)
node('expert',1470,854,'文本 token → 384 个专家中选 4 个',480,'expert')
node('visual',1470,973,'每个路由专家 → 块内选择 token',440,'expert')
node('shared',1470,1100,'另有 1 个共享专家处理所有 token。\n每个专家的中间维度为 5120。',510,'note',105,19)
node('tipC',1470,1275,'技巧 C   /   静态图复制为两帧，\n与视频复用同一时空分块路径。',540,'note',110,20)
drawio(g,out/'minimax_m_4_architecture.drawio')

start('MiniMax-M4    /    算子展开                第 5–68 层    ·    右上角残差相加后输出 H')
node('index',285,143,'索引分支   /   给主分支选块',525,'note',65,25)
node('main',880,143,'MSA2   /   主分支与残差',540,'note',65,25)
node('moe',1490,143,'MoE   /   专家与残差',540,'note',65,25)
node('past',285,1300,'3.  第 n−2 层前馈前状态',365,'new')
node('inorm',285,1170,'第 n 层 RMSNorm',275)
edge('past','inorm','H')
node('iq',150,1030,'Q 投影 · Norm\nRoPE',226,'main',80)
node('ik',420,1030,'K 投影 · Norm\nRoPE',226,'main',80)
for k,x in [('iq',150),('ik',420)]:
    edge('inorm',k,'',(.5,0,.5,1),[(285,1110),(x,1110)])
node('pool',420,884,'2. Softmax 池化\n每 4 个键 → 1 个',245,'new',84)
edge('ik','pool','T × 128')
node('dot',285,730,'缩放点积',390)
edge('iq','dot','16 × 128',(.5,0,60/390,1))
edge('pool','dot','每块 4 × 128',(.5,0,330/390,1))
node('max',285,608,'跨索引头和窗口取最大值',370)
node('top',285,486,'Top-128 块 · 含当前块',340,'config')
chain('dot','max','top')
node('ixnote',285,300,'每块 16 个 token，最多读取 2048 个。\n所有查询头共享块编号。\n第 1、2 层改用本层输入。',520,'note',150,19)
node('x',875,1300,'第 n 层输入',260)
node('norm',875,1170,'RMSNorm',200)
edge('x','norm','H')
node('q',1030,1030,'Q 投影 · QK-Norm\n部分 RoPE',260,'main',84)
node('c',720,1030,'1. 共享 KV 投影\nK 归一化 · 部分 RoPE',285,'new',84)
for k,x in [('q',1030),('c',720)]:
    edge('norm',k,'',(.5,0,.5,1),[(875,1110),(x,1110)])
node('cache',720,882,'KV 缓存',215)
edge('c','cache','T × 256')
node('gather',720,486,'按块读取 KV',245)
edge('cache','gather')
edge('top','gather','块编号',(1,.5,0,.5))
node('tip',875,701,'A   K 用全部 256 维\nV 只用未旋转的 192 维',275,'note',105,18)
node('soft',875,360,'因果 Softmax(QKᵀ / √256) × V',442)
edge('gather','soft','K / V',(.5,0,66/442,1))
edge('q','soft','128 × 256',(.5,0,376/442,1))
node('out',875,249,'拼接 → 输出投影',282)
edge('soft','out','128 × 192')
node('add',1205,249,'＋',58)
edge('out','add','H',(1,.5,0,.5))
edge('x','add','',(1,.5,.5,1),[(1205,1300)])
node('ffnorm',1490,1160,'RMSNorm',230)
node('res',1490,1300,'注意力残差输出 R',315)
edge('add','res','R',(1,.5,0,.5),[(1250,249),(1250,1300)])
edge('res','ffnorm','H')
node('route',1430,1020,'路由投影 → Sigmoid',282,'expert')
node('choose',1430,860,'B   文本按偏置分数选 4 个专家\n视觉由专家在块内选 token',310,'expert',96,18)
node('run',1430,685,'分发至选中专家\nFFN 中间维度 5120',255,'expert',82)
node('sum',1430,510,'按归一化权重求和',256,'expert')
node('shared',1680,685,'共享专家\nFFN 5120',154,'expert',82)
edge('ffnorm','route','',( .5,0,.5,1),[(1490,1094),(1430,1094)])
edge('route','choose','384 个分数')
edge('choose','run','专家编号')
edge('run','sum','每专家 7168')
edge('ffnorm','shared','',(1,.5,.5,1),[(1680,1160)])
edge('ffnorm','run','', (0,.5,0,.5),[(1265,1160),(1265,685)])
edge('choose','sum','',(1,.5,1,.5),[(1595,860),(1595,510)])
node('combine',1430,365,'＋',58)
edge('sum','combine')
edge('shared','combine','',( .5,0,1,.5),[(1680,365)])
node('last',1430,236,'＋',58)
edge('combine','last')
edge('res','last','',(1,.5,1,.5),[(1775,1300),(1775,236)])
drawio(g,out/'minimax_m_4_expanded.drawio')
