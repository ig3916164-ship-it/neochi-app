/* ---------- 外から使う入口 ---------- */
const opt={plane:'A',drive:'A',sunrise:'A',tide:'A',moon:'A',fire:'R1',aurora:'N',train:'A',koi:'N'};
window.SCN3={opt,SC,img,has:id=>!!SC[id],/* true=描けた／false=まだ準備中／null=いままでの描き方にまかせる */draw(x,id,w,h,dpr,t,dt,o){const s=SC[id];if(!s||!gl())return null;if(g.isContextLost())return false;const r=s.draw(x,w,h,dpr,t,dt,o||{});return r===null?null:!!r}};
})();
