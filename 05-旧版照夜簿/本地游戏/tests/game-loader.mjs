import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const vendor=new URL('../dist/vendor/three.module.js',import.meta.url).href;
const fakeThree='data:text/javascript,'+encodeURIComponent(`export * from "${vendor}"; export class WebGLRenderer {
  constructor(){this.shadowMap={};this.domElement=new globalThis.Element();}
  setClearColor(){} setSize(){} setPixelRatio(){} render(){}
}`);
export async function resolve(s,ctx,next){
  if(s==='three')return {url:fakeThree,shortCircuit:true};
  return next(s,ctx);
}
export async function load(url,ctx,next){
  if(url.endsWith('/dist/chapter.js')){
    const src=await readFile(new URL(url),'utf8');
    const modified=src.replace("const $ = id", "const $ = id")
      .replace("  requestAnimationFrame(frame);\n}", "  globalThis.game={realm,state,pos,hero,combat,interact,command,checkpoint:()=>checkpoint,restore,move,hasLineOfSight};\n  requestAnimationFrame(frame);\n}")
      .replace(/  setupModels\(\['player','npc','scout'\]\)\.then[^\n]*;/, '')
      .replace("if((a>=1||realm.active&&realm.id>=2)&&!loadMore)loadMore=setupModels(['echo','boss']);", '');
    if(src===modified||!modified.includes('globalThis.game='))throw new Error('Test boot hook not inserted');
    return {format:'module',source:modified,shortCircuit:true};
  }
  return next(url,ctx);
}
