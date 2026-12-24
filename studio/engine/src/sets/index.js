// Every file in this folder adds sets: export default {name:{doc,indoor,dof,build(k,S,o)}}
const files=import.meta.glob(['./*.js','!./index.js'],{eager:true});
export const SETS=Object.assign({},...Object.keys(files).sort().map(f=>files[f].default).filter(Boolean));
