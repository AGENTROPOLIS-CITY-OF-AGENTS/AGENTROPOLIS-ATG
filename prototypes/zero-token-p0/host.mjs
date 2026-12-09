import http from 'node:http';
import {run} from './kernel.mjs';
const port=8765, host='127.0.0.1:'+port;
const server=http.createServer({maxHeaderSize:4096,requestTimeout:5000,headersTimeout:5000},(req,res)=>{
 res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('Content-Type','application/json; charset=utf-8');
 const reply=(status,obj)=>{res.statusCode=status;res.end(JSON.stringify(obj))};
 if(req.headers.host!==host||req.headers.origin||req.headers['sec-fetch-site']==='cross-site'){reply(403,{error:'local CLI only'});return}
 if(req.method==='GET'&&req.url==='/health'){reply(200,{status:'candidate',authority:'NONE',model_calls:0});return}
 if(req.method!=='POST'||req.url!=='/run'||req.headers['content-type']!=='text/plain'){reply(400,{error:'POST /run text/plain required'});return}
 let size=0,parts=[],closed=false;req.on('data',chunk=>{if(closed)return;size+=chunk.length;if(size>16384){closed=true;reply(413,{error:'source limit'});req.destroy();return}parts.push(chunk)});
 req.on('end',()=>{if(closed)return;try{reply(200,run(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(parts))))}catch{reply(400,{error:'invalid candidate program'})}});
 req.on('error',()=>{closed=true;res.destroy()});
});
server.maxConnections=8;server.maxRequestsPerSocket=10;server.setTimeout(5000,s=>s.destroy());server.listen(port,'127.0.0.1',()=>console.log('Local synthetic ATRALITH runtime: http://'+host));
