const fs=require('fs'),P='index.html';let h=fs.readFileSync(P,'utf8');
const r=(a,b)=>{if(h.split(a).length!==2)throw Error(h.split(a).length-1+' matches: '+a.slice(0,70));h=h.replace(a,()=>b)};
r("const NBIG=16384,NSM=8192;","const NBIG=16384,NSM=8192,NON=2048;");
r("const fb=makeFFT(NBIG),fs=makeFFT(NSM);\n  let B,S,top=-120,now=0;\n  const ref=new Map(),hits=new Map(),streak=new Map();",
`const fb=makeFFT(NBIG),fs=makeFFT(NSM),fo=makeFFT(NON);
  let B,S,top=-120,now=0,onset=-9,arms=0;
  // ref: level before the strike; seen: recent levels; mark: last attack already taken into account; grp: notes asked for together
  const ref=new Map(),hits=new Map(),streak=new Map(),seen=new Map(),mark=new Map(),grp=new Map(),taint=new Set(); // taint: rise already explained by a lower note
  // a new attack shows as a sudden rise across many frequencies at once
  const attack=x=>{const a=fo(x,NBIG-NON),b=fo(x,NBIG-NON-2400);let t=-120,s=0,n=0;
    for(let i=4;i<300;i++)if(a[i]>t)t=a[i];if(t<-75)return 0;
    for(let i=4;i<300;i++)if(a[i]>t-45){n++;s+=Math.min(12,Math.max(0,a[i]-Math.max(b[i],-95)))}return n?s/n:0};`);
r(/  const related=m=>.*\n/.exec(h)[0],
`  const related=m=>{for(const[k,q]of hits)if(now-q.t<.32&&onset<q.on+.11&&!(k!==m&&q.g&&q.g===grp.get(m))&&[0,12,19,24,28,31,-12].includes(m-k))return true;return false};
`);
r("if(S[i]>top)top=S[i]},","if(S[i]>top)top=S[i];\n      if(t-onset>.1&&attack(x)>ATT)onset=t},");
r("arm(ms){for(const m of ms){ref.delete(m);streak.delete(m)}},","arm(ms){arms++;for(const m of ms){grp.set(m,arms);taint.delete(m);for(const k of[m,'12:'+(m-12),'19:'+(m-19)]){ref.delete(k);streak.delete(k);mark.delete(k)}}},");
const a=h.indexOf("const out=[],rose=(m,need)=>{"),b=h.indexOf("      for(const m of ms){\n        const{c,up}=rose(m,4);");if(a<0||b<0)throw 1;
h=h.slice(0,a)+`const out=[],rose=(k,lv,need,m)=>{
        let q=seen.get(k);if(!q||now-q.at(-1)[0]>.2)seen.set(k,q=[]);q.push([now,lv]);if(q.length>12)q.shift();
        let r=ref.get(k);
        if(r===undefined){ref.set(k,lv);mark.set(k,onset);return false}
        if(onset>mark.get(k)){mark.set(k,onset); // measure from just before the newest attack
          const p=q.filter(e=>e[0]<onset-.02).at(-1);if(p){r=m===undefined||taint.delete(m)?p[1]:Math.min(r,p[1]);ref.set(k,r)}}
        if(m!==undefined&&related(m)){ref.set(k,Math.max(r,lv));return false}
        if(lv<r){ref.set(k,lv);r=lv}
        return lv>r+need};
      const pw=a=>{let p=0;for(const x of a)if(x!==null)p+=10**(x/10);return p?10*Math.log10(p):-120};
      // lower notes that could be mistaken for a wanted one, judged only on partials the wanted note does not have
      const subs=new Map();
      for(const m of ms)for(const d of[12,19]){const k=m-d;if(k<33||ms.includes(k))continue;
        if([...grp].some(([j,g])=>g===grp.get(m)&&j!==m&&[0,12,19,24,28,31].includes(k-j)))continue;
        const c=look(k),h=c.h;subs.set(d+':'+k,{c,up:rose(d+':'+k,pw(d===12?[h[0],h[2],h[4]]:[h[0],h[1],h[3],h[4]]),5)})}
`+h.slice(b);
r("const{c,up}=rose(m,4);","const c=look(m),q=hits.get(m),up=rose(m,c.lv,q&&now-q.t<1.5&&onset>q.on+.11?2:4,m);");
r("const s=subs.get(m-d);","const s=subs.get(d+':'+(m-d));");
r("const good=c.ok&&up","if(fake)taint.add(m);\n        const good=c.ok&&up");
r("hits.set(m,now);","hits.set(m,{t:now,on:Math.max(onset,now-.25),g:grp.get(m)});");
r("function makeListener(sr){","const ATT=3;\nfunction makeListener(sr){");
fs.writeFileSync(process.argv[2]||P,h)
