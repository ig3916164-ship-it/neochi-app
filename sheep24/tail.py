import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from split import *
sel={int(k):v for k,v in json.load(open('sel.json')).items()};C=json.load(open('cand.json'));A=pickle.load(open('/tmp/e24u.pkl','rb'))
env=lambda x:[round(float(20*np.log10(np.sqrt(np.mean(x[i:i+960]**2))+1e-9))) for i in range(0,len(x)-960,960)]
cache={}
def bounds(k):
    if k in cache:return cache[k]
    x=load(f'raw/{k}.mp3');S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
    g=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda j:-g[j])[:4]);b=[0]+[j+1 for j in cut]+[len(S)]
    cache[k]=(x,[(S[b[j]][0],S[b[j+1]-1][1]) for j in range(5)]);return cache[k]
print('47の3回');
for r in C:
    if r['n']==47:
        x,B=bounds(r['k']);a,e=B[r['j']];print(r['k'],r['j'],'選' if sel[47]['k']==r['k'] else '','終わり前0.5s',env(x[e-24000:e+5760]),'| その後1s',env(x[e+5760:e+5760+48000]))
print('切った後ろ0.6秒に音が残っているもの')
for n,s in sorted(sel.items()):
    x,B=bounds(s['k']);a,e=B[s['j']];st=e+5760;nx=B[s['j']+1][0]-2400 if s['j']<4 else len(x);t=x[st:min(st+28800,nx)]
    v=env(t);m=max(v) if v else -99
    if m>-52:print(n,s['k'],m,v)
# 最後の「き/ひき」の聞こえやすさ：最後の0.35秒のうち、いちばん大きい所（体の大きさとの差）
L={}
for n,s in sel.items():
    u=A[s['k'],s['j']];b=rmsdb(u);v=env(u[-int(.12*SR)-int(.22*SR):]);L[n]=max(v)-b
print('終わりが弱い順',sorted([(round(d,1),n) for n,d in L.items()])[:20])
