function compile(source){
 if(typeof source!=="string"||source.length>16384||/[^\x09\x0a\x0d\x20-\x7e]/.test(source))throw Error("invalid source");
 const symbols=new Map(),code=[],names=new Set(),id="[a-z][a-z0-9_]{0,47}",operand="(?:\\$"+id+"|-?(?:0|[1-9][0-9]{0,8})|true|false)";
 function arg(s){if(s[0]==="$"){const key=s.slice(1);if(!symbols.has(key))throw Error("unknown reference");return {ref:key,type:symbols.get(key)}}if(s==="true"||s==="false")return {value:s==="true",type:"bool"};if(!/^-?(0|[1-9][0-9]{0,8})$/.test(s))throw Error("invalid integer");return {value:Number(s),type:"int"}}
 function define(key,type){if(symbols.has(key))throw Error("duplicate fact");symbols.set(key,type)}
 for(const raw of source.split(/\r?\n/)){const line=raw.trim();if(!line||line.startsWith("#"))continue;if(code.length>=128)throw Error("instruction limit");let m;
 if(m=line.match(new RegExp("^fact ("+id+") = ("+operand+")$"))){const a=arg(m[2]);if("ref" in a)throw Error("fact requires literal");define(m[1],a.type);code.push({op:"fact",key:m[1],a});}
 else if(m=line.match(new RegExp("^derive ("+id+") = (add|sub|mul|ge|eq|and|or) ("+operand+") ("+operand+")$"))){const [_,key,op,aa,bb]=m,a=arg(aa),b=arg(bb);let t;if(["add","sub","mul","ge"].includes(op)){if(a.type!=="int"||b.type!=="int")throw Error("integer operands required");t=op==="ge"?"bool":"int"}else if(op==="eq"){if(a.type!==b.type)throw Error("matching types required");t="bool"}else{if(a.type!=="bool"||b.type!=="bool")throw Error("boolean operands required");t="bool"}define(key,t);code.push({op,key,a,b});}
 else if(m=line.match(new RegExp("^when ("+operand+") emit ("+id+")$"))){const a=arg(m[1]);if(a.type!=="bool")throw Error("boolean condition required");if(names.has(m[2]))throw Error("duplicate observation");names.add(m[2]);code.push({op:"observe",name:m[2],a});}
 else throw Error("unsupported syntax");
 }return code;
}
function run(source){const program=compile(source),facts=new Map(),observations=[];const val=a=>"ref" in a?facts.get(a.ref):a.value;
 for(const i of program){const a=val(i.a),b=i.b?val(i.b):undefined;let result;switch(i.op){case "fact":result=a;break;case "add":result=a+b;break;case "sub":result=a-b;break;case "mul":result=a*b;break;case "ge":result=a>=b;break;case "eq":result=a===b;break;case "and":result=a&&b;break;case "or":result=a||b;break;case "observe":if(a)observations.push({kind:"synthetic_observation",name:i.name,verification:"UNVERIFIED",authority:"NONE"});continue;default:throw Error("unsupported operation")}if(typeof result==="number"&&(!Number.isSafeInteger(result)||Math.abs(result)>999999999))throw Error("integer bound exceeded");facts.set(i.key,result)}
 return {profile:"atralith.zero-token.candidate.v0",simulation:true,authority:"NONE",model_calls:0,llm_tokens:0,instructions:program.length,facts:Object.fromEntries(facts),observations};
}
export {compile,run};
