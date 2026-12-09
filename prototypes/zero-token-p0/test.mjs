import {run} from './kernel.mjs';
const demo="fact budget = 100\nfact cost = 30\nderive available = sub $budget $cost\nderive eligible = ge $available 50\nwhen $eligible emit review_candidate\n";
function reject(s){try{run(s);return false}catch{return true}}
const cases=[["deterministic arithmetic",()=>run(demo).facts.available===70],
["conditional observation",()=>run(demo).observations[0].name==="review_candidate"],
["no model calls",()=>run(demo).model_calls===0&&run(demo).llm_tokens===0],
["authority none",()=>run(demo).authority==="NONE"&&run(demo).observations.every(x=>x.authority==="NONE")],
["false condition",()=>run("fact ready = false\nwhen $ready emit denied").observations.length===0],
["boolean operators",()=>run("derive both = and true false").facts.both===false],
["equality",()=>run("derive same = eq 7 7").facts.same===true],
["stable result",()=>JSON.stringify(run(demo))===JSON.stringify(run(demo))],
["reject unknown reference",()=>reject("derive x = add $unknown 1")],
["reject duplicates",()=>reject("fact x = 1\nfact x = 2")],
["reject mismatched type",()=>reject("derive x = add true 1")],
["reject integer condition",()=>reject("when 1 emit yes")],
["reject authority command",()=>reject("execute transfer")],
["reject arbitrary code",()=>reject("eval process.exit()")],
["reject unicode",()=>reject("fact x = 1\u200b")],
["reject bound overflow",()=>reject("derive x = mul 999999999 999999999")],
["reject excessive instructions",()=>reject(Array.from({length:129},(_,i)=>"fact x"+i+" = 1").join("\n"))],
["reject excessive source",()=>reject("#"+"a".repeat(16384))],
["reject duplicate observations",()=>reject("when true emit x\nwhen true emit x")],
["reject mixed equality",()=>reject("derive x = eq true 1")],
["reject negative overflow",()=>reject("derive x = sub -999999999 1")],
["safe special property",()=>Object.hasOwn(run("fact constructor = 1").facts,"constructor")],
["reject literal alias",()=>reject("fact x = 1\nfact y = $x")],
["reject duplicate derived",()=>reject("fact x = 1\nderive x = add 1 2")]];
for(const [name,f] of cases){if(!f())throw Error(name);console.log('PASS '+name)}
