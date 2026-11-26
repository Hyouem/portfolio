import fs from 'node:fs/promises';import path from 'node:path';
const files=['index.html','mauricio.png','robots.txt','sitemap.xml','assets/site.js','assets/studio.js','assets/work.css','assets/work.js','assets/edition.js','assets/edition.css','assets/cinematic.js','assets/cinematic.css','assets/mark.svg','assets/curriculo-pt.pdf','assets/curriculo-en.pdf','data/github.json','data/certificates.json','data/showcase-v11.json'];
await fs.rm('dist',{recursive:true,force:true});await fs.mkdir('dist');
for(const f of files){await fs.mkdir(path.dirname(path.join('dist',f)),{recursive:true});await fs.copyFile(f,path.join('dist',f));}
for(const d of ['assets/logos','assets/visuals','assets/evidencias/v11']){await fs.mkdir(path.join('dist',d),{recursive:true});await fs.cp(d,path.join('dist',d),{recursive:true});}
console.log('Static build: dist');
