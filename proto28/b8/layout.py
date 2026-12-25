# 飛び出す絵本：レシピごとの「立つ絵」の置き方。画面は横390×縦292.5（本の見開きの上）。
# P(名前, 中心x, 足もとy, 幅, 出る順0〜1, 出るときの傾き, 動き)  動き：sway=ゆれる bobi=ふわふわ glow=あかり flip=左右反転
# 生の指定は [名前, 左, 上, 幅, 出る順, 傾き, 動き]。s=星 b=泡 r=雨つぶ f=ひらひら落ちるもの rp=波紋 w=ことば eq=ゆれる棒 st=湯気
def P(n,cx,by,w,dl,rot=0,kind=''):return ('P',n,cx,by,w,dl,rot,kind)
CA=['pt_cloudA',88,136,214,0,0,'']
CF=[['pt_cloudB',76,188,78,.60,-4,''],['pt_cloudA',214,184,104,.64,4,'flip']]
def stars(pts,d0=.68):return [['s',x,y,w,d0+i*.025,0,''] for i,(x,y,w) in enumerate(pts)]
def bubs(pts,d0=.70):return [['b',x,y,w,d0+i*.02,0,''] for i,(x,y,w) in enumerate(pts)]
def rain(n,x0,x1,y0,y1,dist,d0=.66):
    import random;r=random.Random(7);return [['r',round(x0+(x1-x0)*(i+r.random())/n,1),round(y0+(y1-y0)*r.random(),1),1.3,d0+i*.012,0,'',dist+r.randint(-12,12)] for i in range(n)]
def fl(pts,kind='',dist=60,d0=.68):return [['f',x,y,w,d0+i*.02,0,kind,dist] for i,(x,y,w) in enumerate(pts)]
def rips(pts,d0=.66):return [['rp',x-w/2,y-w/2,w,d0+i*.03,0,''] for i,(x,y,w) in enumerate(pts)]
def words(pts,d0=.66):return [['w',x,y,sz,d0+i*.04,0,'',t] for i,(x,y,sz,t) in enumerate(pts)]
def eqs(x,y,n,w,gap,hs,d0=.66):return [['eq',x+i*(w+gap),y-hs[i%len(hs)],w,d0+i*.015,0,'',hs[i%len(hs)]] for i in range(n)]
def steam(pts,d0=.66):return [['st',x,y,w,d0+i*.04,0,''] for i,(x,y,w) in enumerate(pts)]
SPA=[CA,['pt_wave',98,92,196,.07,-5,''],['pt_moon',134,50,72,.15,-14,'sway'],['pt_bottle',136,107,35,.25,-9,''],['pt_towel',193,141,74,.33,7,''],['pt_lantern',258,133,31,.41,9,'glow'],['pt_brush',104,158,70,.49,-12,'flip'],
  ['pt_cloudB',76,188,78,.57,-4,''],['pt_cloudA',214,184,104,.61,4,'flip']]+stars([(207,52,12),(171,69,11),(113,91,9),(188,87,7),(266,78,9)],.66)+bubs([(229,66,13),(213,90,21),(111,117,11),(91,134,24),(182,145,12),(166,166,20),(275,123,22),(251,124,10),(238,183,20),(293,188,12)])
WAIT=[CA,['pt_moon',160,60,66,.15,-14,'sway']]+CF+stars([(232,62,12),(118,96,9),(262,104,8)])
LAY={'spa':SPA,
 'rain':[CA,P('rain_cloud',196,112,232,.06,-3,'bobi'),P('rain_house',246,186,66,.14,4),P('rain_window',146,188,44,.22,-5),P('rain_lamp',292,200,26,.30,6,'glow'),P('rain_tent',106,200,62,.38,-6),
   P('rain_umb',196,170,64,.46,-8,'sway'),P('rain_car',204,208,72,.54,5)]+CF+rain(30,92,304,98,150,70),
 'oku':[CA,P('oku_steam',196,142,204,.06,-4,'bobi'),['pt_moon',118,44,56,.13,-14,'sway'],P('oku_shell',238,188,68,.20,5),P('oku_bottle',152,190,29,.27,-6),P('oku_stones',106,202,54,.34,-5),P('oku_candle',288,200,34,.41,6,'glow'),
   P('oku_bowl',200,210,56,.48,3),P('oku_brush',148,216,42,.54,-10)]+CF+stars([(196,50,11),(262,70,9),(160,84,8)])+bubs([(222,96,14),(250,118,9),(176,112,18),(132,128,10),(270,150,16),(98,160,12),(206,150,9),(300,176,11)]),
}
