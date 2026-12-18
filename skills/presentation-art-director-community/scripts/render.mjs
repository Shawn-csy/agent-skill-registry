import {FileBlob,PresentationFile} from '@oai/artifact-tool';
import fs from 'node:fs/promises';
let root=process.env.PAD_OUT||'outputs';
for(let f of (await fs.readdir(root)).filter(f=>f.endsWith('.pptx'))){
 const p=await PresentationFile.importPptx(await FileBlob.load(root+'/'+f));
 let k=0,dir=root+'/'+f.slice(0,-5);
 await fs.mkdir(dir,{recursive:true});
 for(let slide of p.slides.items){
 let b=await p.export({slide,format:'png',scale:1.5});
 await fs.writeFile(dir+'/'+(++k)+'.png',new Uint8Array(await b.arrayBuffer()));
 }
 console.log(f,k)
}
