// Trời, nước, ánh sáng và chu kỳ ngày – đêm
import * as THREE from 'three';
import { U, FOG_GLSL } from './materials.js';

const c = (h) => new THREE.Color(h);
export const PALETTES = [
  { name: 'Nắng mai', top: c(0x2d7fc4), mid: c(0xa8d2e2), hor: c(0xf2ddb8), sun: c(0xffe2b0), sunI: 4.5, sunFog: c(0xffdca4).multiplyScalar(1.15), hemiS: c(0xb4d8f2), hemiG: c(0x7c6a44), hemiI: 1.15, dens: .0074, water: c(0x1c6a5e), elev: .5, az: .55, night: 0, exp: .96, disc: 1 },
  { name: 'Hoàng hôn', top: c(0x3a4f96), mid: c(0xee8f6a), hor: c(0xf0a873), sun: c(0xffa060), sunI: 4.2, sunFog: c(0xff9c5c).multiplyScalar(1.35), hemiS: c(0xa8a4e0), hemiG: c(0x6a4a3c), hemiI: 1.05, dens: .0086, water: c(0x2a4058), elev: .3, az: .2, night: .4, exp: 1.02, disc: 1 },
  { name: 'Đêm hoa đăng', top: c(0x060a24), mid: c(0x24356e), hor: c(0x3a3a68), sun: c(0xa9c4ff), sunI: 2.2, sunFog: c(0x8a90d8).multiplyScalar(.7), hemiS: c(0x5c74c0), hemiG: c(0x3a2430), hemiI: 1.05, dens: .0092, water: c(0x0a1c34), elev: .6, az: -.6, night: 1, exp: 1.18, disc: .55 },
  { name: 'Sương sớm', top: c(0x6aaed0), mid: c(0xf2dcc8), hor: c(0xe2e0d6), sun: c(0xfff0d0), sunI: 4.2, sunFog: c(0xfff0d0).multiplyScalar(1.12), hemiS: c(0xc0dcec), hemiG: c(0x6e6a48), hemiI: 1.15, dens: .0098, water: c(0x3a7a70), elev: .5, az: -.9, night: 0, exp: .94, disc: 1 },
];
// trời tuyết: chỉ dùng cố định cho vòng tuyết, không nằm trong vòng đổi giờ của chạy vô tận
PALETTES.push({ name: 'Tuyết', top: c(0x4f86c0), mid: c(0xaecbe2), hor: c(0xcfdeea), sun: c(0xfff0dc), sunI: 3.6, sunFog: c(0xfff6ea), hemiS: c(0xc4d6ea), hemiG: c(0x6a7686), hemiI: 1.05, dens: .0085, water: c(0xb8cddd), elev: .38, az: .3, night: 0, exp: .72, disc: .8 }); // trời xanh trong, nắng xiên, bớt chói để tuyết không cháy trắng
const CYC = 4;

export class Env {
  constructor(scene, renderer) {
    this.scene = scene; this.r = renderer; this.cur = {}; for (const k in PALETTES[0]) { const v = PALETTES[0][k]; this.cur[k] = v.isColor ? v.clone() : v; }
    scene.fog = new THREE.FogExp2(0xffffff, .01);
    this.sun = new THREE.DirectionalLight(0xffffff, 3); this.sun.castShadow = true; const s = this.sun.shadow; s.mapSize.set(2048, 2048); s.camera.left = -34; s.camera.right = 34; s.camera.top = 34; s.camera.bottom = -34; s.camera.near = 1; s.camera.far = 130; s.bias = -.0006; s.normalBias = .05; s.radius = 3;
    scene.add(this.sun, this.sun.target); this.hemi = new THREE.HemisphereLight(); scene.add(this.hemi);
    this.torch = new THREE.PointLight(0xff9040, 0, 17, 1.6); scene.add(this.torch);
    const u = this.u = { top: { value: c(0) }, mid: { value: c(0) }, hor: { value: c(0) }, sunC: { value: c(0) }, night: { value: 0 }, disc: { value: 1 }, uTime: U.uTime, uSunDir: U.uSunDir, uSunFog: U.uSunFog, uNoise: U.uNoise };
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({
      uniforms: u, side: THREE.BackSide, depthWrite: false, depthTest: false,
      vertexShader: `varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*vec4(mat3(modelViewMatrix)*position,1.); }`,
      fragmentShader: `varying vec3 vD; uniform vec3 top,mid,hor,sunC,uSunDir,uSunFog; uniform float night,uTime,disc; uniform sampler2D uNoise;
      float h1(vec3 p){ return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5453); }
      float ridge(float a,float s,float o){ float x=a*s+o; float n=texture2D(uNoise,vec2(x*.11,o*.37)).r; float m=texture2D(uNoise,vec2(x*.47,o*.71)).g; float k=smoothstep(.42,.62,n); return k*(.55+.6*m)+.12*n; }
      void main(){ vec3 d=normalize(vD); float y=d.y; float s=max(dot(d,uSunDir),0.);
        vec3 col=mix(mid,top,smoothstep(.04,.62,y)); col=mix(hor,col,smoothstep(-.02,.24,y));
        // mây
        if(y>.015){ vec2 p=d.xz/(y+.13); float t=uTime*.004; float n=texture2D(uNoise,p*.055+t).r*.62+texture2D(uNoise,p*.17-t*1.3).g*.28+texture2D(uNoise,p*.46+t*2.).r*.13;
          float cl=smoothstep(.50,.78,n)*smoothstep(.02,.2,y); float lit=smoothstep(.45,.9,texture2D(uNoise,p*.055+t+uSunDir.xz*.03).r);
          vec3 cc=mix(mix(mid,vec3(1.),.35)*(1.-night*.72)+sunC*.25*(1.-night*.6), mix(top,mid,.55)*.72, lit); cc+=uSunFog*pow(s,6.)*.55; col=mix(col,cc,cl*.82); }
        if(night>.3){ vec3 q=floor(d*170.); float st=step(.9972,h1(q))*smoothstep(.05,.35,y); col+=st*(night-.3)*1.6*(.6+.4*sin(uTime*3.+h1(q+3.)*40.)); }
        col+=uSunFog*(pow(s,5.)*.30+pow(s,40.)*.45);
        float dd=smoothstep(.99885,.9992,dot(d,uSunDir)); vec3 sd=sunC*(night>.8? 2.2-.9*texture2D(uNoise,d.xy*9.).r : 9.); col=mix(col,sd,dd*disc);
        // núi đá vôi nhiều lớp
        float a=atan(d.x,d.z)/6.28318*22.; vec3 fogc=mix(hor,uSunFog,pow(max(dot(normalize(vec3(d.x,.0,d.z)),uSunDir),0.),5.)*.6);
        for(int i=0;i<3;i++){ float f=float(i); float hh=(.17-.045*f)*ridge(a,.9+.5*f,f*7.3+1.)+.012; float e=smoothstep(hh+.003,hh-.003,y);
          vec3 mc=mix(top*.35+hor*.22,fogc,.78-.2*f); mc=mix(mc,fogc,smoothstep(hh,-.005,y)*.85); col=mix(col,mc,e); }
        col=mix(col,fogc,smoothstep(.035,-.02,y)); gl_FragColor=vec4(col,1.); }`,
    })); this.sky.frustumCulled = false; this.sky.renderOrder = -10; scene.add(this.sky);
    this.wu = { wc: { value: c(0) }, sunC: u.sunC, top: u.top, mid: u.mid, hor: u.hor, uTime: U.uTime, uSunDir: U.uSunDir, uSunFog: U.uSunFog, uNoise: U.uNoise, uFogY: U.uFogY, uFogK: U.uFogK, fogColor: { value: scene.fog.color }, dens: { value: .01 } };
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(700, 700).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
      uniforms: this.wu, vertexShader: `varying vec3 vWp; void main(){ vec4 w=modelMatrix*vec4(position,1.); vWp=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `varying vec3 vWp; uniform vec3 wc,sunC,top,mid,hor,uSunDir,uSunFog,fogColor; uniform float uTime,dens; uniform sampler2D uNoise; ${FOG_GLSL}
      float H(vec2 p){ return texture2D(uNoise,p*.021+uTime*.006).r+.5*texture2D(uNoise,p*.063-uTime*.011).g+.22*texture2D(uNoise,p*.19+uTime*.02).r; }
      void main(){ vec2 p=vWp.xz; float e=.35; float h=H(p); vec3 N=normalize(vec3((h-H(p+vec2(e,0.)))*1.1,1.,(h-H(p+vec2(0.,e)))*1.1));
        vec3 V=normalize(cameraPosition-vWp); vec3 R=reflect(-V,N); float F=.04+.96*pow(1.-max(dot(N,V),0.),4.);
        vec3 sk=mix(hor,mix(mid,top,smoothstep(.04,.6,R.y)),smoothstep(0.,.25,R.y)); vec3 col=mix(wc*(.55+.5*h),sk*.9,clamp(F,0.,1.));
        col+=sunC*pow(max(dot(R,uSunDir),0.),260.)*7.+uSunFog*pow(max(dot(R,uSunDir),0.),14.)*.35;
        float foam=smoothstep(.86,.93,texture2D(uNoise,p*.11+vec2(uTime*.02,0.)).b)*.12; col+=foam*hor;
        gl_FragColor=vec4(applyFog(col,vWp,fogColor,dens),1.); }`,
    })); this.water.position.y = -7; scene.add(this.water);
    this.pm = new THREE.PMREMGenerator(renderer); this.envScene = new THREE.Scene(); this.lastK = -1; this.set(0, true);
  }
  // k: vị trí liên tục trên vòng palette
  set(k, force) {
    const fix = k >= CYC && k === Math.floor(k) && k < PALETTES.length, n = CYC, i = fix ? k : Math.floor(k) % n, f0 = fix ? 0 : k - Math.floor(k), f = THREE.MathUtils.smoothstep(f0, .62, 1), A = PALETTES[i], B = fix ? A : PALETTES[(i + 1) % n], q = this.cur;
    for (const key in A) { const a = A[key], b = B[key]; if (a.isColor) q[key].copy(a).lerp(b, f); else if (typeof a === 'number') q[key] = a + (b - a) * f; }
    // mặt trời lặn hẳn rồi mới đổi vị trí -> giảm sáng giữa lúc chuyển
    const dip = 1 - .55 * Math.sin(f * Math.PI);
    U.uSunDir.value.set(-Math.sin(q.az) * Math.cos(q.elev), Math.sin(q.elev), -Math.cos(q.az) * Math.cos(q.elev)); U.uSunFog.value.copy(q.sunFog); { const e = Math.max(q.elev, .92), z = q.az + .35; (this.ld ??= new THREE.Vector3()).set(-Math.sin(z) * Math.cos(e), Math.sin(e), -Math.cos(z) * Math.cos(e)); } // nắng rọi cao hơn mặt trời một chút để lọt qua tán lá
    this.sun.color.copy(q.sun); this.sun.intensity = q.sunI * dip; this.hemi.color.copy(q.hemiS); this.hemi.groundColor.copy(q.hemiG); this.hemi.intensity = q.hemiI;
    const u = this.u; u.top.value.copy(q.top); u.mid.value.copy(q.mid); u.hor.value.copy(q.hor); u.sunC.value.copy(q.sun); u.night.value = q.night; u.disc.value = q.disc;
    this.wu.wc.value.copy(q.water); this.wu.dens.value = q.dens; this.scene.fog.color.copy(q.hor); this.scene.fog.density = q.dens * (this.fogMul ?? 1); this.wu.dens.value = q.dens * (this.fogMul ?? 1); this.r.toneMappingExposure = q.exp;
    const key = i + Math.round(f * 5) / 5; if (force || key !== this.lastK) { this.lastK = key; const p = this.sky.parent; this.envScene.add(this.sky); const rt = this.pm.fromScene(this.envScene, 0, 1, 500); p?.add(this.sky); if (!p) this.scene.add(this.sky); this.rt?.dispose(); this.rt = rt; this.scene.environment = rt.texture; this.scene.environmentIntensity = .55; }
    return PALETTES[f > .5 && !fix ? (i + 1) % n : i].name;
  }
  follow(p, fwd) {
    this.water.position.x = p.x; this.water.position.z = p.z;
    const x = p.x + fwd.x * 22, z = p.z + fwd.z * 22, g = 68 / 2048 * 4; // bám lưới để bóng không rung
    this.sun.target.position.set(Math.round(x / g) * g, p.y, Math.round(z / g) * g); this.sun.position.copy(this.sun.target.position).addScaledVector(this.ld, 65);
    this.torch.position.set(p.x + fwd.x * 1.5, p.y + 3, p.z + fwd.z * 1.5); this.torch.intensity = this.cur.night * 26 * (.92 + .08 * Math.sin(U.uTime.value * 11));
  }
}
