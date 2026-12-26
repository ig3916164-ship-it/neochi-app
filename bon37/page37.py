import json,re
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read()
i=s.index('const D=')+8;D,e=json.JSONDecoder().raw_decode(s[i:]);D=[d for d in D if d['id']!='B37_bonten']
N=dict(id='B37_bonten',cat='自分で録った音（12/26）',name='梵天（録音）',mood='送ってもらった「梵天録音」をそのまま。音量だけ上げています（＋8.9dB）。とても低い音が中心なので、イヤホンで聞いてください。',orig='音の中身・長さは変えていない（切っていない・雑音も取っていない）',len=55,file='a/B37_bonten.mp3')
D=[N]+D;s=s[:i]+json.dumps(D,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">【12/26】いちばん上に、送ってもらった「梵天（録音）」を足しました。その下は、ねんねのことば（6つの言葉）の「かすかなささやき」の試作14個です。どちらも<b>イヤホンで</b>聞いてください。◎○△×とメモをつけて「結果をコピー」で送ってください。音は私には聞こえません。</p>',s,flags=re.S)
open(P,'w',encoding='utf8').write(s);print(len(D),D[0]['id'])
