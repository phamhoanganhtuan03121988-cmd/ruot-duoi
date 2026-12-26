import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { U } from './materials.js';

// hạt: bụi, lấp lánh, lá rơi, đom đóm
const N = 900;
export class Particles {
  constructor(scene) {
    this.p = new Float32Array(N * 3); this.v = new Float32Array(N * 3); this.c = new Float32Array(N * 4); this.s = new Float32Array(N); this.l = new Float32Array(N); this.ml = new Float32Array(N); this.g = new Float32Array(N); this.s0 = new Float32Array(N); this.a0 = new Float32Array(N); this.i = 0;
    const g = this.geo = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('col', new THREE.BufferAttribute(this.c, 4)); g.setAttribute('sz', new THREE.BufferAttribute(this.s, 1));
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { h: { value: 800 } },
      vertexShader: `attribute vec4 col; attribute float sz; varying vec4 vC; uniform float h; void main(){ vC=col; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=min(sz*h/max(-m.z,.5),200.); }`,
      fragmentShader: `varying vec4 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=pow(max(1.-d,0.),1.5); gl_FragColor=vec4(vC.rgb*a, max(vC.a,0.)*a); }` });
    this.o = new THREE.Points(g, this.mat); this.o.frustumCulled = false; scene.add(this.o);
  }
  // add: 0 = khói mờ (che), 1 = phát sáng
  emit(x, y, z, vx, vy, vz, life, size, r, g, b, add = 1, grav = 0, a = 1) { const i = this.i = (this.i + 1) % N; this.p.set([x, y, z], i * 3); this.v.set([vx, vy, vz], i * 3); this.l[i] = this.ml[i] = life; this.s0[i] = size; this.g[i] = grav; this.a0[i] = a; (this.col ??= new Float32Array(N * 4)).set([r, g, b, add], i * 4); }
  burst(p, n, col, sp = 4, size = .16, life = .6, grav = 6) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, e = Math.random() * 2 - .6, q = sp * (.4 + Math.random() * .8); this.emit(p.x, p.y, p.z, Math.cos(a) * q, e * q, Math.sin(a) * q, life * (.5 + Math.random() * .7), size * (.6 + Math.random() * .8), col[0], col[1], col[2], 1, grav); } }
  dust(p, n, sp = 1.4, c = [.5, .42, .32]) { for (let i = 0; i < n; i++) this.emit(p.x + (Math.random() - .5) * .5, p.y + .08, p.z + (Math.random() - .5) * .5, (Math.random() - .5) * sp, .3 + Math.random() * .8, (Math.random() - .5) * sp, .4 + Math.random() * .3, .3 + Math.random() * .3, c[0], c[1], c[2], 0, -.3, .15); }
  update(dt) { const { p, v, l, c, s, col } = this; if (!col) return; for (let i = 0; i < N; i++) { if (l[i] <= 0) { s[i] = 0; continue; } l[i] -= dt; const k = i * 3, q = Math.max(0, l[i] / this.ml[i]); v[k + 1] -= this.g[i] * dt; p[k] += v[k] * dt; p[k + 1] += v[k + 1] * dt; p[k + 2] += v[k + 2] * dt; const f = Math.min(1, q * 2.2, (1 - q) * 9 + .2) * this.a0[i], add = col[i * 4 + 3]; c[i * 4] = col[i * 4] * f; c[i * 4 + 1] = col[i * 4 + 1] * f; c[i * 4 + 2] = col[i * 4 + 2] * f; c[i * 4 + 3] = add ? 0 : f; s[i] = this.s0[i] * (add ? .5 + q * .5 : 1.7 - q * .8); } for (const n of ['position', 'col', 'sz']) this.geo.attributes[n].needsUpdate = true; }
}

const Grade = { uniforms: { tDiffuse: { value: null }, sun: { value: new THREE.Vector3() }, ray: { value: new THREE.Color() }, asp: { value: 1 }, danger: { value: 0 }, speed: { value: 0 }, lines: { value: 0 }, flash: { value: new THREE.Vector4() }, t: U.uTime },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform vec3 sun, ray; uniform float asp, danger, speed, lines, t; uniform vec4 flash;
  float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
  void main(){ vec2 c=vUv-.5; vec3 col;
    if(speed>.01){ col=vec3(0.); float w=0.; for(int i=0;i<7;i++){ float k=1.-float(i)*.0055*speed*smoothstep(.12,.7,length(c)); col+=texture2D(tDiffuse,.5+c*k).rgb; w+=1.; } col/=w; } else col=texture2D(tDiffuse,vUv).rgb;
    if(sun.z>.01){ vec2 d=(sun.xy-vUv)/20.; vec2 u=vUv+d*h(vUv+fract(t)); float s=0., w=1.; for(int i=0;i<20;i++){ vec3 q=texture2D(tDiffuse,clamp(u,0.,1.)).rgb; s+=smoothstep(.75,2.2,dot(q,vec3(.33)))*w; w*=.93; u+=d; }
      vec2 e=(vUv-sun.xy)*vec2(asp,1.); col+=ray*s*.030*sun.z*exp(-dot(e,e)*1.6); }
    float l=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(l),col,1.14); col=mix(col*vec3(.94,1.,1.07),col*vec3(1.05,1.,.95),smoothstep(0.,.8,l));
    float v=dot(c*vec2(1.05,1.15),c*vec2(1.05,1.15)); col*=1.-v*.85; col=mix(col,vec3(.55,.02,.0)*(.4+l),danger*smoothstep(.12,.6,v)*.8);
    if(lines>.01){ float u=atan(c.y,c.x)*30./3.14159, w=abs(fract(u)-.5), n=h(vec2(floor(u),floor(t*16.))), r=length(c*vec2(asp,1.)); col=mix(col,vec3(1.,.96,.88),step(.84,n)*(1.-smoothstep(.03,.11,w))*smoothstep(.38,1.,r)*lines*.4); }
    col=mix(col,flash.rgb,flash.w*(.3+smoothstep(.04,.45,v)*.7));
    gl_FragColor=vec4(max(col,0.),1.); }` };

export class Post {
  constructor(r, scene, cam) {
    this.r = r; this.cam = cam; this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
    const c = this.c = new EffectComposer(r, this.rt); c.addPass(new RenderPass(scene, cam)); this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .42, .55, 1.0); c.addPass(this.bloom); this.grade = new ShaderPass(Grade); c.addPass(this.grade); c.addPass(new OutputPass()); this.v = new THREE.Vector3(); this.d = new THREE.Vector3(); this.fl = this.grade.uniforms.flash.value;
  }
  size(w, h, pr) { this.c.setPixelRatio(pr); this.c.setSize(w, h); this.grade.uniforms.asp.value = w / h; }
  // clear = 1 (vòng tuyết): nền sáng khắp nơi nên tắt gần hết tia nắng, bloom, nhoè tốc độ để hình rõ nét
  // fx 0: không hào quang, không tia nắng, không nhoè tốc độ; 1: chỉ hào quang nhẹ; 2: đủ
  setFx(n) { this.fx = n; this.bloom.enabled = n > 0; }
  setClear(on) { this.clear = on ? 1 : 0; this.bloom.strength = on ? .12 : .42; this.bloom.threshold = on ? 1.6 : 1.0; }
  render(danger, speed, lines = 0) {
    if (this.clear) speed *= .3; if (this.fx < 2) speed = 0;
    const u = this.grade.uniforms, d = this.cam.getWorldDirection(this.d), k = Math.max(0, d.dot(U.uSunDir.value)) * (this.clear ? .12 : 1) * (this.fx < 2 ? 0 : 1); this.v.copy(this.cam.position).addScaledVector(U.uSunDir.value, 300).project(this.cam);
    u.sun.value.set(this.v.x * .5 + .5, this.v.y * .5 + .5, THREE.MathUtils.smoothstep(k, .45, .85)); u.ray.value.copy(U.uSunFog.value); u.danger.value = danger; u.speed.value = speed; u.lines.value = lines; this.c.render();
  }
}
