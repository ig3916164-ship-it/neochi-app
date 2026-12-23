# デザイン案（2回目）を書き出す道具の共通部分
import json,re,os
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'..','project')
A=json.load(open(os.path.join(HERE,'assets.json')));D=json.load(open(os.path.join(HERE,'data.json')))
def B(k):return '/_blob/'+A[k]
ZM="'Zen Maru Gothic', sans-serif";NS="'Noto Sans JP', sans-serif"
BG='#14182a';TX='#f2f1f4';MU='#a8a9b1';GOLD='#e6da92';INK='#1c2230';CARD='#1f2433'
FONT='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700&family=Noto+Sans+JP:wght@400;500;700&display=swap">'
def hx(c):c=c.lstrip('#');return [int(c[i:i+2],16) for i in (0,2,4)]
def mix(c1,c2,t):
    a,b=hx(c1),hx(c2);return '#%02x%02x%02x'%tuple(round(a[i]*t+b[i]*(1-t)) for i in range(3))
def icon(svg):
    # アプリの本物のアイコン（svg(s.icon) の中身）を、単独で描ける形にする
    s=re.sub(r'<defs>.*?</defs>','',svg,flags=re.S);s=re.sub(r'<g class="du">.*?</g>','',s,flags=re.S)
    inner=re.search(r'<svg[^>]*>(.*)</svg>',s,flags=re.S).group(1)
    return re.sub(r'<(\w+)([^<>]*?)\s*/>',r'<\1\2></\1>',inner)
def ic(svg,size=20):return f'<svg class="ai" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true">{icon(svg)}</svg>'
PLAY=lambda size,fill:f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 5.6v12.8L19 12z" fill="{fill}"></path></svg>'
BASECSS='''body{margin:0}
a{color:#e6da92}a:hover{color:#fff}
button{font:inherit;color:inherit;cursor:pointer;border:0;padding:0;background:none;text-align:left}
.hs{overflow-x:auto;scrollbar-width:none}.hs::-webkit-scrollbar{display:none}
.ai{fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.ai .f{fill:currentColor;fill-opacity:.24}
.rt>*{flex-shrink:0}p,.ka{word-break:keep-all;overflow-wrap:anywhere}.bal{text-wrap:balance}'''
def wb(s):return s.replace('・','・<wbr>')  # 「・」のところでだけ折り返す
def uniq(names):  # となり合う同じ名前は1つにまとめる
    out=[]
    for n in names:
        if not out or out[-1]!=n:out.append(n)
    return out
def page(title,w,h,body,script,css='',interactive=True):
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONT}
<style>
{BASECSS}
{css}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{script}
</script>
</body>
</html>
'''
def write(name,html):
    assert '{{' not in re.sub(r'\{\{\s*[\w.$]+\s*\}\}','',html.split('<script type="text/x-dc"')[0]),'式の穴は使えません: '+name
    open(os.path.join(OUT,name),'w').write(html);print(name,len(html))
