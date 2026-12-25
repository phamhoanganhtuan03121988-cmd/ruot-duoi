import p from 'puppeteer-core'; import fs from 'fs'; const w=ms=>new Promise(r=>setTimeout(r,ms));
const exe=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(f=>fs.existsSync(f));
const b=await p.launch({executablePath:exe,headless:'new',userDataDir:process.cwd()+'/w5/prof',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--mute-audio'],defaultViewport:{width:300,height:400}});
const pg=await b.newPage(); pg.on('pageerror',e=>console.log('ERR',e.stack?.slice(0,600)));
await pg.goto('file:///I:/'+encodeURIComponent('Game Rượt Đuổi')+'/RuotDuoi.html'); await pg.waitForFunction("document.getElementById('load')?.classList.contains('gone')",{timeout:40000});
await pg.evaluate("requestAnimationFrame=()=>0; document.getElementById('ui').style.display='none'; document.getElementById('load').style.display='none'"); await w(200);

const o=await pg.evaluate(()=>{ const H=G_.hero,N=48,out=[]; H.root.parent.position.set(0,0,0); H.root.parent.rotation.set(0,0,0); H.blend.run=1; for(const n of ['jump','slide','fall']) H.blend[n]=0;
 const ms=[]; H.root.traverse(m=>{ if(m.isSkinnedMesh){ const S=m.skeleton,ft=[H.lL.t,H.lR.t].map(b=>S.bones.indexOf(b)),g=m.geometry.attributes,l=[[],[]]; for(let v=0;v<g.position.count;v++) for(let c=0;c<4;c++) for(const s of [0,1]) if(g.skinIndex.getComponent(v,c)===ft[s]&&g.skinWeight.getComponent(v,c)>.5) l[s].push(v); if(l[0].length) ms.push([m,l]); } });
 const V=H.root.position.clone(); for(let k=0;k<N;k++){ const row=[]; for(const s of [0,1]){ const ph=((k/N*.5)-.61+(s?.5:0)+2)*Math.PI*2; H.ph=ph-(7.2+16*.38)/60; H.update(1/60,'run',16,1); H.root.updateMatrixWorld(true); let lo=9; for(const [m,l] of ms) for(const v of l[s]){ V.fromBufferAttribute(m.geometry.attributes.position,v); m.applyBoneTransform(v,V); V.applyMatrix4(m.matrixWorld); lo=Math.min(lo,V.y); } row.push(H.hips.position.y-lo,lo); } out.push(row.map(v=>+v.toFixed(4))); } return out; });
console.log(JSON.stringify(o));
await b.close();
