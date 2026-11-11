"""CSA2: producer / main attention / indexer, with explicit write-vs-read contracts."""
def redraw(d):
 g=d.g;ns=d.ns;g.update(width=3600,height=2930)
 def place(key,cx,y,w=None,h=None,text=None):
  n=ns[key];_,_,ow,oh=n['box'];w=ow if w is None else w;h=oh if h is None else h
  n['box']=[cx-w/2,y,w,h]
  if text is not None:n['label']=text
 def panel(key,title,x,y,w,h):
  place(key,x+w/2,y,w,h);place(key+'_title',x+w/2,y+10,w-20,48,title)
 panel('compressor','Global KV producer — Full layers only',30,190,1000,1940)
 panel('indexer','Indexer — Full / Reindex layers',2310,190,1260,1940)
 panel('modes','Cross-layer sharing: write / refresh / reuse',30,2170,1600,670)
 panel('candidates','Candidate blocks — create at L20, filter at later Reindex',1670,2170,1900,670)
 place('title',1800,10,3540,75,'DeepSeek-V4.1-Flash  |  CSA2: write global KV · select positions · read local + global')
 place('symbols',1800,100,3540,65,'B=batch · S=query · T=history · Tg=floor(T/r) · TL=S prefill /128 decode · M≤128+512 slots\nG=shared global KV · I=shared index K · J=global positions · C=candidate mask · named ports refer to the same tensor')
 comp=[('c_input',530,2040,900,46),('c_wkv',300,1920,300,64),('c_wgate',780,1920,380,64),('c_values',300,1800,320,46),('c_scores',780,1800,380,46),('c_softmax',780,1680,380,64),('c_product',530,1560,400,46),('c_sum',530,1440,350,46),('c_norm',530,1320,270,46),('c_latent',530,1200,420,64),('c_rope',530,1080,330,64),('c_fp4',530,960,350,64),('c_cache',530,840,380,64)]
 for row in comp:place(*row)
 ns['c_cache']['label']='G · shared global KV\n[B,Tg,512]'
 place('compressor_params',530,280,900,250)
 place('compressor_state',530,580,900,130)
 # Three independent indexer paths, followed by separately displayed reductions.
 index=[('i_qr',2500,2040,280,46),('i_latent',2920,2040,320,46),('i_h',3360,2040,290,46),('i_wq',2500,1920,310,64),('i_wk',2920,1920,310,64),('i_ww',3360,1920,350,64),('i_ropeq',2500,1800,280,46),('i_normk',2920,1800,280,46),('i_scale',3360,1800,350,64),('i_fp4q',2500,1680,320,64),('i_ropek',2920,1680,350,64),('i_fp4k',2920,1560,320,64),('i_q',2500,1560,300,46),('i_cache',2920,1440,380,64),('i_dot',2860,1300,800,46),('i_relu',2860,1190,210,46),('i_sum',2860,970,440,46),('i_causal',2860,750,650,46),('i_candidate',2860,640,650,64),('i_top',2860,530,350,46),('i_sort',2860,430,440,46),('i_j',2860,260,560,46)]
 for row in index:place(*row)
 ns['i_sum']['label']='Sum over 32 index heads'
 ns['i_candidate']['label']='Mask by C\nReindex layers only'
 ns['i_sort']['label']='Sort selected positions'
 ns['i_cache']['label']='I · shared index K cache\n[B,Tg,128]'
 d.node('i_weight','Head weights × ReLU scores',2860,1080,560,46,'elementwise',locator='Indexer.forward: relu scores times weights before sum')
 d.node('i_reduce','TP all-reduce · if TP>1',2860,860,530,46,'elementwise',locator='Indexer.forward: conditional distributed all_reduce')
 d.node('i_offset','Valid: +TL (local KV length)\ninvalid: -1',2860,340,560,64,'selection',locator='Indexer.forward: final torch.where on sorted positions')
 # Clear legacy geometry before re-routing the new layout.
 for e in g['edges']:
  e.pop('ports',None);e.pop('points',None)
 def edge(a,b):return next(e for e in g['edges'] if e['source']==a and e['target']==b)
 edge('i_relu','i_sum')['target']='i_weight';edge('i_scale','i_sum')['target']='i_weight'
 edge('i_sum','i_causal')['source']='i_reduce'
 edge('i_sort','i_j')['source']='i_offset'
 d.edge('i_weight','i_sum','[B,S,32,Tg]');d.edge('i_sum','i_reduce','[B,S,Tg]');d.edge('i_sort','i_offset','[B,S,≤512]')
 # Full layers never apply the decoder candidate restriction to their own TopK.
 edge('i_causal','i_candidate').update(label='Reindex',condition='layer > candidate_source_layer_id')
 d.edge('i_causal','i_top','Full: skip C',[1,.5,1,.5],[[3250,773],[3250,553]],role='candidate_bypass')
 edge('i_causal','i_top')['condition']='Full sources L2/L8/L14/L20'
 edge('c_wkv','c_norm').update(ports=[0,.5,0,.5],points=[[60,1952],[60,1343]],condition='r=1')
 edge('c_wkv','c_values')['condition']='r=2';edge('c_input','c_wgate')['condition']='r=2'
 edge('i_scale','i_weight').update(ports=[.5,0,1,.5],points=[[3360,1103]])
 d.params('index_config','HF text_config',['/text_config/index_n_heads','/text_config/index_head_dim','/text_config/index_topk'],3200,265,330,230,17)
 # The missing middle: actual Q/K/V attention consumer, with local and global stores.
 d.panel('read','CSA2 main attention — read local + global',1070,190,1200,1940,'#a7773e')
 ops=[('a_h','Current-layer input h',1680,2040,1040,'tensor'),('a_qdown','Linear Q down\n5120→1280',1320,1940,300,'projection'),('a_qnorm','RMSNorm1280',1320,1840,260,'normalization'),('a_qup','Linear Q up\n1280→64×512',1320,1740,310,'projection'),('a_qrope','RoPE tail64',1320,1620,260,'position'),('a_q','Q [B,S,64,512]',1320,1500,290,'tensor'),('a_kv','Linear KV\n5120→512',1930,1940,300,'projection'),('a_knorm','RMSNorm512',1930,1840,260,'normalization'),('a_krope','RoPE tail64',1930,1740,260,'position'),('a_fp8','FP8 Q/DQ · all512\nincluding RoPE tail',1930,1620,320,'cache'),('a_local','Local SWA KV\nprefill:S /decode:128',1930,1500,260,'cache'),('a_global','G [B,Tg,512]\nfrom active Full owner',1570,1380,260,'cache'),('a_concat','Concat local + global KV',1930,1380,420,'tensor'),('a_window','SWA positions\n[B,S,≤128]',2190,1860,140,'selection'),('a_j','J [B,S,≤512]',2190,1740,140,'selection'),('a_indices','Concat indices\nSWA IDs + J',2170,1500,180,'selection'),('a_gather','Gather selected K=V',1930,1260,420,'selection'),('a_scores','QKᵀ /sqrt(512)',1680,1150,800,'attention'),('a_sink','Sink [64]',1320,1050,220,'tensor'),('a_softmax','Softmax · sink in denominator',1680,1050,480,'attention'),('a_value','Attention weights × V',1680,950,420,'attention'),('a_inverse','Inverse RoPE tail64',1680,850,320,'position'),('a_groups','Reshape to8 head groups',1680,750,350,'tensor'),('a_oquant','FP8 Q/DQ',1680,650,260,'cache'),('a_oa','Grouped Oa\n8 ×(4096→1024)',1680,550,360,'projection'),('a_flatten','Flatten groups: 8×1024',1680,460,350,'tensor'),('a_ob','Linear Ob\n8192→5120',1680,360,300,'projection'),('a_out','Attention output',1680,270,320,'tensor')]
 for k,t,cx,y,w,r in ops:
  d.node(k,t,cx,y,w,role=r,font=16 if k in ['a_window','a_j','a_indices'] else 20,locator='Attention._window_kv / _compress_kv / forward 701–791; sparse_attn kernel')
 d.chain(['a_h','a_qdown','a_qnorm','a_qup','a_qrope','a_q','a_scores'],['[B,S,5120]','[B,S,1280]','[B,S,1280]','[B,S,64,512]','','Q [B,S,64,512]'])
 d.chain(['a_h','a_kv','a_knorm','a_krope','a_fp8','a_local','a_concat','a_gather','a_scores'],['[B,S,5120]','[B,S,512]','[B,S,512]','[B,S,512]','','[B,TL,512]','[B,TL+Tg,512]','K [B,S,M,512]'])
 d.edge('a_global','a_concat','',[1,.5,0,.5])
 d.edge('a_window','a_indices','',[1,.5,1,.5],[[2265,1892],[2265,1532]])
 d.edge('a_j','a_indices','');d.edge('a_indices','a_gather','[B,S,M]',[.5,0,1,.5],[[2170,1283]])
 d.chain(['a_scores','a_softmax','a_value','a_inverse','a_groups','a_oquant','a_oa','a_flatten','a_ob','a_out'],['[B,S,64,M]','[B,S,64,M]','[B,S,64,512]','[B,S,64,512]','[B,S,8,4096]','[B,S,8,4096]','[B,S,8,1024]','[B,S,8192]','[B,S,5120]'])
 d.edge('a_sink','a_softmax','',[1,.5,0,.5]);d.edge('a_gather','a_value','V [B,S,M,512]',[1,.5,1,.5],[[2225,1283],[2225,973]])
 place('a_scores',1680,1160)
 d.node('a_invalid','Mask invalid slots (index = -1)',1680,1110,500,34,'selection',font=17,source='kernel',locator='sparse_attn_kernel: invalid selected positions get -inf scores before softmax')
 edge('a_scores','a_softmax').update(target='a_invalid',label='')
 d.edge('a_invalid','a_softmax','')
 d.params('attention_config','HF text_config',['/text_config/num_attention_heads','/text_config/head_dim','/text_config/q_lora_rank','/text_config/o_groups','/text_config/o_lora_rank','/text_config/sliding_window'],1100,270,380,430,17)
 # Source sharing is now compact and horizontal, separate from the computation above.
 place('source_params',830,2240,1500,140)
 for k,cx,text in [('mode_full',285,'L20 · Full\nwrite G/I; compute J20'),('mode_reindex',825,'L24 · Reindex\nread G/I; compute J24'),('mode_reuse',1365,'L25 · Reuse\nread G/I/J24')]:place(k,cx,2420,450,90,text)
 edge('mode_full','mode_reindex').update(label='G,I',ports=[1,.5,0,.5]);edge('mode_reindex','mode_reuse').update(label='G,I,J24',ports=[1,.5,0,.5])
 place('mode_scope',420,2570,700,180,'L0–1: SWA only\nEncoder KV owners L2/L8/L14: r=2\nDecoder KV owner L20: r=1\nL21–23 reuse J20')
 place('kv_scope',1200,2570,730,180,'Full writes the shared G/I caches\nReindex refreshes J; Reuse reads it\nSharing is within the same forward query\nLocal SWA KV remains layer-specific')
 # A clearly separated first-stage / second-stage candidate pipeline.
 for k,cx,y,w,h in [('b_scores',2110,2740,650,46),('b_max',2110,2620,760,64),('b_newest',2110,2500,720,64),('b_top',2110,2380,760,64),('r_score',3250,2740,580,64),('r_mask',3250,2620,580,46),('r_top',3250,2500,580,64),('r_output',3250,2380,580,64)]:place(k,cx,y,w,h)
 place('candidate_params',2730,2250,450,230)
 place('candidate_scope',2730,2530,450,230,'Candidate cap: ≤2048×8 =16384\nReference uses dense scoring\nthen candidate masking')
 place('footer',1800,2870,3520,40,'Official @314113f · complete CSA2 read path + source ownership · logical gather shapes; reference Q/DQ is not packed-cache benchmarking')
 g['port_bindings'].update(G=dict(source='c_cache',target='a_global',shape=['B','Tg',512],meaning='Same active KV owner cache; an alias, not a second projection'),J=dict(source='i_j',target='a_j',shape=['B','S','≤512'],meaning='Fresh at Full/Reindex, otherwise shared'),Qr=dict(source='a_qnorm',target='i_qr',shape=['B','S',1280]),C=dict(source='b_top',target='i_candidate',shape=['B','S','Tg'],condition='Produced only by L20; applied only at Reindex L24/L28/L32/L36'),L20_scores=dict(source='i_causal',target='b_scores',shape=['B','S','Tg'],condition='L20 only'),Reindex_scores=dict(source='i_causal',target='r_score',shape=['B','S','Tg'],condition='Later Reindex layers only'))
 g['port_bindings']['C_detail']=dict(source='b_top',target='r_mask',shape=['B','S','Tg'],meaning='Same C mask shown in its candidate-level expansion')
 g['diagram_level']='csa2_detail'
 g['tensor_contracts']=dict(TL='S during full prefill, 128 ring capacity during decode',M='SWA slots plus selected global slots, at most 128+512; invalid slots ignored',selected_kv=['B','S','M',512],attention_scores=['B','S',64,'M'],output=['B','S',5120])
 g['limitations']+=['Selected KV gather is a logical tensor contract; the sparse kernel may stream reads without materializing it.','Local SWA storage during full prefill is S positions even though each query reads only its causal window.']
 return d.finish()
