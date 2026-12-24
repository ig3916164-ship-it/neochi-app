// 雨粒の数の確認：なくなった理由を数える（合体・画面の外へ・ワイパー 以外で消えていないか）
const fs=require('fs');const src=fs.readFileSync('src/a_base.js','utf8'),r=fs.readFileSync('src/b_rain.js','utf8');
const code=`const {sin,cos,abs,min,max,sqrt,pow,exp,floor,hypot,atan2,PI}=Math,TAU=PI*2,clamp=(v,a,b)=>v<a?a:v>b?b:v;`+src.match(/const rng=.*?};\n/s)[0]+r.slice(r.indexOf('class Rain{'),r.indexOf('const DROP_VS'))+';return Rain';
const Rain=new Function(code)();
for(const [nm,a] of [['小雨',.35],['ふつう',.6],['本降り',1]]){const S=new Rain({w:390,h:844,k:1,max:3000,rate:60,slide:.5,seed:11});S.warm(26);S.rate=26+240*a*a;S.slide=.16+1.5*a;
  let gone=0,mer=0,out=0;const D=S.del.bind(S),M=S.merge.bind(S);let inM=0;S.del=i=>{if(inM)mer++;else if(S.X[i]<-12||S.X[i]>402||S.Y[i]>856||S.Y[i]<-16)out++;else gone++;D(i)};S.merge=(i,j)=>{inM=1;M(i,j);inM=0};
  const n0=S.n,L=[];for(let t=0;t<600;t+=1/30){S.step(1/30);if((t*30|0)%3600===0)L.push(S.n)}const sz=[...S.S.slice(0,S.n)].sort((a,b)=>a-b);let shr=0;console.log(nm,'はじめ',n0,'10分の推移',L.join(' '),'おわり',S.n,'／合体',mer,'画面の外',out,'理由なく消えた',gone,'大きさ 中央',sz[sz.length>>1].toFixed(2),'最大',sz[sz.length-1].toFixed(2),'滑り中',S.FL.slice(0,S.n).filter(x=>x===1).length)}
