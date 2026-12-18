const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=__dirname,manifest=path.join(root,'MANIFIESTO_SHA256.csv');
function walk(d){let a=[];for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())a.push(...walk(p));else a.push(p)}return a}
const rows=walk(root).filter(p=>path.resolve(p)!==path.resolve(manifest)).map(p=>{const b=fs.readFileSync(p),st=fs.statSync(p);return {path:path.relative(root,p).split(path.sep).join('/'),bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex'),modified_utc:st.mtime.toISOString()}}).sort((a,b)=>a.path.localeCompare(b.path));
const esc=x=>'"'+String(x).replaceAll('"','""')+'"';let lines=['path,bytes,sha256,modified_utc',...rows.map(r=>[r.path,r.bytes,r.sha256,r.modified_utc].map(esc).join(','))];fs.writeFileSync(manifest,lines.join('\n')+'\n');console.log(JSON.stringify({entries:rows.length,excluded:'MANIFIESTO_SHA256.csv itself'},null,2));
