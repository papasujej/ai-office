// Every file in this folder adds props: export default {type:{doc,build(k,p)}} where build returns {anchor,radius,top,grip,lit,part,act,light}.
import {Kit,Prop,bake} from '../kit.js';
const files=import.meta.glob(['./*.js','!./index.js'],{eager:true});
export const PROPS=Object.assign({},...Object.keys(files).sort((a,b)=>(a==='./rescue.js')-(b==='./rescue.js')||(a<b?-1:1)).map(f=>files[f].default).filter(Boolean));   // rescue.js last: its full-size car, train and rope take over the old toy ones
export function makeProp(id,type,p={}){const d=PROPS[type];if(!d)throw Error('Unknown prop: '+type);const k=new Kit(id+type+(p.seed||'')),o=d.build(k,p)||{};bake(k.g);if(p.size)k.g.scale.setScalar(p.size);const q=new Prop(id,type,k.g,{state:p.state,...o});q.ticks=k.ticks;return q}
