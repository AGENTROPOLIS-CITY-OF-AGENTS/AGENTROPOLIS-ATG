import {readFileSync} from 'node:fs';
import {run} from './kernel.mjs';
try{const bytes=readFileSync(0);if(bytes.length>16384)throw Error('source limit');console.log(JSON.stringify(run(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),null,2))}catch(e){console.error(e.message);process.exitCode=1}
