"use strict";
// The browser does not import the Python parser or its example trees.
function createCodec(data){
  const dict=new Map(data.words.map(row=>[row.form,row.kind]));
  const digits="0123456789abcdef";
  const invalid=()=>{throw new Error("Invalid frame")};
  function literal(token){
    if(/^@[\p{L}\p{N}_]+(?:[.-][\p{L}\p{N}_]+)*$/u.test(token))return "name";
    if(/^#-?[0-9]+(?:\.[0-9]+)?(?:[A-Z]{3}|%|e[+-]?[0-9]+)?$/.test(token))return "number";
    if(/^#(?:[01]\d|2[0-3]):[0-5]\d$/.test(token))return "number";
    if(/^#\d{4}-\d\d-\d\d$/.test(token)){
      const iso=token.slice(1), date=new Date(iso+"T00:00:00Z");
      if(!iso.startsWith("0000") && !isNaN(date) && date.toISOString().slice(0,10)===iso)return "number";
    }
  }
  function parse(text){
    const tokens=text.split(" ");
    if(tokens.length>256 || [...text].length>8192)throw Error("Sentence too long");
    const kinds=tokens.map((w,i)=>{
      const k=dict.get(w)||literal(w);
      if(!k)throw Error("Unknown word #"+(i+1)+" · "+w);
      return k;
    });
    let pos=0;
    const gaps=[];
    const take=(...k)=>k.includes(kinds[pos])?tokens[pos++]:null;
    const require=(...k)=>{
      const token=take(...k);
      if(!token)throw Error("Expected "+k.join(" / ")+" · #"+(pos+1));
      return token;
    };
    function nominal(){
      const owner=take("owner");
      if(owner)return {owner,possessor:nominal(),possessed:nominal()};
      const relative=take("relative");
      if(relative){
        gaps.push(0);
        const condition=clause();
        if(gaps.pop()!==1)throw Error("Expected one la");
        return {relative,condition,head:nominal()};
      }
      const embedded=take("embedded","quote");
      if(embedded){
        const node={embedded,clause:clause()};
        if(take("boundary"))node.end="u";
        return node;
      }
      const atom=take("pronoun","name","number");
      if(atom==="la"){
        if(!gaps.length)throw Error("Unbound la");
        gaps[gaps.length-1]++;
      }
      if(atom)return atom;
      let quantity=take("plural");
      if(!quantity && kinds[pos]==="digit"){
        quantity=[];
        while(kinds[pos]==="digit")quantity.push(take("digit"));
      }
      const measure=Array.isArray(quantity)?take("measure"):null;
      const qualities=[];
      while(kinds[pos]==="adj")qualities.push(take("adj"));
      const head=require("noun");
      return quantity||qualities.length?{quantity,measure,qualities,head}:head;
    }
    function clause(){
      const link=take("link");
      if(link)return {link,left:clause(),right:clause()};
      const context=take("context");
      if(context)return {context,value:nominal(),clause:clause()};
      const greeting=take("greeting");
      if(greeting)return {greeting};
      const n={subject:null,tense:null,negation:null,aspect:null,verb:null,object:null,question:null};
      if(take("command"))n.command="pe";
      else {n.subject=nominal();n.tense=take("tense")}
      n.negation=take("negation");
      n.aspect=take("aspect");
      if(take("voice"))n.voice="wa";
      n.verb=n.voice?require("verb"):require("verb","intransitive","copula");
      const k=kinds[pos-1];
      if(k==="copula" && kinds[pos]==="adj"){
        n.object=take("adj");
        if(tokens[pos]==="ipi"){n.comparison=take("verb");n.standard=nominal()}
      }else if(k!=="intransitive")n.object=nominal();
      if(!n.command)n.question=take("question");
      return n;
    }
    const tree=clause();
    if(pos!==tokens.length)throw Error("Unexpected word #"+(pos+1));
    return tree;
  }
  const hex=b=>b.toString(16).padStart(2,"0");
  function encode(text){
    parse(text);
    if(/[@#]/.test(text))return "0005"+Array.from(new TextEncoder().encode(text),hex).join("");
    return text.split(" ").map(word=>word.split("-").map((root,i,parts)=>{
      const header=root.length+(i<parts.length-1?128:0);
      return hex(header)+[...root].map(c=>digits[data.letters.indexOf(c)]).join("")+(root.length%2?"0":"");
    }).join("")).join("");
  }
  function decode(source){
    const code=source.toLowerCase().replace(/\s/g,"");
    if(!/^[a-f0-9]+$/.test(code)||code.length%2||code.length>65540)invalid();
    let text="";
    if(code.startsWith("0005")){
      const bytes=Uint8Array.from(code.slice(4).match(/../g)||[],x=>parseInt(x,16));
      text=new TextDecoder("utf-8",{fatal:true}).decode(bytes);
    }else{
      for(let i=0;i<code.length;){
        const header=parseInt(code.slice(i,i+2),16), size=header&127;
        i+=2;
        if(!size||i+size>code.length)invalid();
        for(const c of code.slice(i,i+size))text+=data.letters[parseInt(c,16)];
        i+=size+size%2;
        if(i<code.length)text+=header&128?"-":" ";
      }
    }
    if(encode(text)!==code)invalid();
    return text;
  }
  return {parse,encode,decode};
}
if(typeof module!=="undefined")module.exports=createCodec;
