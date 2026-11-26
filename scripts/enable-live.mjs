import fs from 'node:fs/promises';
import path from 'node:path';
const file=path.resolve('assets/site.js');let js=await fs.readFile(file,'utf8');
const original="async function readJson(path){const r=await fetch(path);if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}";
const replacement=`const liveData = location.protocol==='https:' && location.hostname==='portfolio-mauricio-santos.vercel.app';
const liveBase='https://raw.githubusercontent.com/Hyouem/portfolio/main/';
const remoteData=new Set(), forceLocal=new Set();
function validData(path,d){if(path==='data/github.json')return Array.isArray(d?.repositories)&&d.repositories.length>0&&d.repositories.every(r=>typeof r.name==='string'&&typeof r.url==='string');if(path==='data/certificates.json')return Array.isArray(d?.certificates)&&d.certificates.length>0&&d.certificates.every(c=>typeof c.id==='string'&&typeof c.url==='string');if(path==='data/showcase-v11.json')return Array.isArray(d);return false;}
async function readJson(path){if(liveData&&!forceLocal.has(path)){try{const r=await fetch(liveBase+path,{signal:AbortSignal.timeout(4000),credentials:'omit'});if(r.ok){const d=await r.json();if(validData(path,d)){remoteData.add(path);return d;}}}catch{}}const r=await fetch(path);if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}`;
const needle='const img=new Image();img.src=item.file;await img.decode();';
const cover="const img=new Image();let coverFile=item.file;if(remoteData.has('data/showcase-v11.json')){img.crossOrigin='anonymous';coverFile=liveBase+item.file+(item.sha256?'?v='+encodeURIComponent(item.sha256):'');}img.src=coverFile;await img.decode();";
if(js.includes('const liveData =')){console.log('Live data already enabled');process.exit(0)}
if(!js.includes(original)||!js.includes(needle)||!js.includes('return {repo,item,fp:fingerprint(img)};')||!js.includes('covers.set(repo.name,item.file)'))throw Error('Versao inesperada do JS aprovado');
js=js.replace(original,replacement).replace(needle,cover).replace('return {repo,item,fp:fingerprint(img)};','return {repo,item:{...item,file:coverFile},fp:fingerprint(img)};').replace('selected=accepted.map(x=>x.repo);',"if(!accepted.length&&remoteData.has('data/showcase-v11.json')){remoteData.delete('data/showcase-v11.json');forceLocal.add('data/showcase-v11.json');try{return await selectShowcase();}finally{forceLocal.delete('data/showcase-v11.json');}}selected=accepted.map(x=>x.repo);");await fs.writeFile(file,js);console.log('Live data habilitado sem alterar HTML ou CSS.');
