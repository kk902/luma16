"use strict";
const {words, units, examples, rules, categories, letters, relations, sounds} = window.LUMA;
const $ = id => document.getElementById(id);
const byForm = new Map(words.map(w => [w.form,w]));
const read = key => {try {return localStorage.getItem("luma."+key)} catch {return null}};
const save = (key,v) => {try {localStorage.setItem("luma."+key,v)} catch {}};
let lang = read("lang")==="en" ? "en" : "zh";
const t = (zh,en) => lang==="zh" ? zh : en;
const tabs = {learn:["课程","Learn"],words:["词典","Words"],translate:["翻译","Translate"],lab:["实验室","Lab"],study:["测验","Test"]};
const intro = (label,title,desc) => '<div class="intro"><div class="kicker">'+label+'</div><h1>'+title+'</h1><p>'+desc+'</p></div>';
const studied = new Set((read("studied")||"").split(",").filter(f=>byForm.has(f)));
let unit=0, line=0, q=0;
const art = '<svg class="art" viewBox="-140 -140 280 280" aria-hidden="true">'+
 Array.from({length:16},(_,i)=>'<rect x="-12" y="-136" width="24" height="91" rx="12" fill="'+["#ff7857","#ffbf9e","#a298ee","#e6f49f"][i%4]+'" transform="rotate('+i*22.5+')"/>').join("")+'</svg>';
const button = (id,title,cls="") => '<button class="'+cls+'" id="'+id+'">'+title+'</button>';

function learn(){
 const current=units[unit], ids=current.phrases, phrase=examples[ids[line]];
 $("app").innerHTML=intro("Luma16 · v1.0 / 01",t("今天，学一句 Luma16","Your first words in Luma16"),t("从问候开始，跟着对话练习语序。","Start with a greeting and build your way up to clauses."))+
 '<div class="board"><div class="hero">'+art+'<div class="kicker">UNIT 0'+(unit+1)+' / '+current[lang]+'</div>'+
 '<div><strong>'+phrase.luma+'</strong><h2>'+phrase[lang]+'</h2></div><div class="row">'+button("back","←","alt")+
 '<small>'+(line+1)+' / '+ids.length+'</small>'+button("next",t("下一句 →","Next →"))+button("detail",t("拆解","Explore"),"alt right")+
 '</div></div><div id="practice" class="panel stack"></div></div>'+
 '<div class="row section"><h2>'+t("八节入门课","Eight short lessons")+'</h2><small>'+current["tip_"+lang]+'</small></div>'+
 '<div class="grid">'+units.map((u,i)=>'<button class="unit '+(i===unit?"on":"")+'" data-unit="'+i+'"><span class="kicker">0'+(i+1)+'</span><b>'+u[lang]+'</b><small>'+u.phrases.length+t(" 句话"," phrases")+'</small></button>').join("")+'</div>';
 $("back").ariaLabel=t("前一句","Previous");
 $("back").onclick=()=>{if(line)line--;else{unit=(unit+7)%8;line=units[unit].phrases.length-1}learn()};
 $("next").onclick=()=>{if(++line>=ids.length){unit=(unit+1)%8;line=0}learn()};
 $("detail").onclick=()=>{location.hash="lab/"+ids[line]};
 document.querySelectorAll("[data-unit]").forEach(b=>b.onclick=()=>{unit=Number(b.dataset.unit);line=0;learn();window.scrollTo(0,0)});
 quiz();
}

function quiz(){
 const pool=words.filter(w=>!w.form.includes("-") && w.kind==="noun");
 const day=Math.floor(Date.now()/86400000);
 const choices=[0,1,2,3].map(i=>pool[(day+q*17+i*31)%pool.length]);
 const answer=choices[(day+q*7)%4];
 $("practice").innerHTML='<div class="row"><span class="tag">'+t("每日练习","Daily practice")+'</span><small class="right">'+t("已答对 ","Learned ")+studied.size+' / '+pool.length+'</small></div>'+
 '<h2>'+answer.form+' <small>'+answer.ipa+'</small></h2><div class="options">'+choices.map(w=>button("q"+w.id,w[lang])).join("")+'</div><div class="row" id="feedback" aria-live="polite"></div>';
 choices.forEach(w=>$("q"+w.id).onclick=()=>{
   const ok=w===answer;
   choices.forEach(c=>$("q"+c.id).disabled=true);
   $("q"+answer.id).className="correct";
   if(ok){studied.add(w.form);save("studied",[...studied].join(","))}
   else $("q"+w.id).className="wrong";
   $("feedback").innerHTML='<b>'+(ok?t("答对了","Correct"):answer[lang])+'</b>'+button("again",t("下一题 →","Next →"));
   $("again").onclick=()=>{q++;quiz()};
 });
}

function wordList(term=""){
 $("app").innerHTML=intro("Luma16 / 02",t("探索词典","Dictionary"),t("输入汉字、英文、Luma16 或编号，点开词卡查看用法。","Search by spelling, English, Chinese or ID. Select a word to inspect it."))+
 '<div class="tabs"><input type="search" id="query" placeholder="'+t("试试 火山、爱、puka","Try volcano, love, puka")+'"><select id="cat" aria-label="Category"><option value="">'+t("全部分类","All categories")+'</option>'+
 categories.map(c=>'<option value="'+c.id+'">'+c[lang]+'</option>').join("")+'</select></div><div id="result"></div>';
 $("query").value=term;
 let limit=24;
 function search(){
   speech.stop();
   const key=$("query").value.trim().toLowerCase();
   const items=words.filter(w=>(!$("cat").value||$("cat").value===w.category)&&[w.form,w.id,w.en,w.zh].some(x=>x.toLowerCase().includes(key)));
   $("result").innerHTML='<p>'+items.length+t(" 个结果"," results")+'</p><div id="worddetail"></div><div class="grid">'+items.slice(0,limit).map(w=>
    '<button data-word="'+w.form+'" class="word"><small>'+w.id+' · '+w.kind+'</small><b>'+w.form+'</b>'+w[lang]+'</button>').join("")+'</div>'+(items.length>limit?'<div class="row">'+button("more",t("加载更多","Show more"))+'</div>':"");
   if($("more"))$("more").onclick=()=>{limit+=24;search()};
   document.querySelectorAll("[data-word]").forEach(b=>b.onclick=()=>{
     speech.stop();
     const w=byForm.get(b.dataset.word), components=w.form.split("-");
     const ex=examples.find(r=>r.luma.split(" ").includes(w.form))||
       examples.find(r=>r.luma.split(/[ -]/).includes(w.form));
     const practice=window.LUMA.drills[w.form];
     $("worddetail").innerHTML='<section class="panel stack"><h2>'+w.form+' · '+w.ipa+'</h2><p>'+w.zh+' / '+w.en+'</p>'+
       (components.length>1?'<div>'+components.map(c=>c+' ('+byForm.get(c)[lang]+')').join(" + ")+' · '+relations[w.form].join(", ")+'</div>':"")+
       (ex?'<div>'+ex.luma+' · '+ex[lang]+'</div>':'<div>'+t("句型练习","Syntax drill")+' · '+practice+'</div>')+
       '<div class="row">'+button("listenWord",t("分音节听","Play syllables"),"primary")+'<output id="wordSound"></output></div>'+button("inspectWord",t("查看语法树","Inspect grammar"))+'</section>';
     speech.bindWord(w.form);
     $("inspectWord").onclick=()=>{location.hash=ex?"lab/"+examples.indexOf(ex):"lab/"+w.form};
     $("worddetail").scrollIntoView({block:"nearest"});
   });
 }
 $("query").oninput=$("cat").onchange=()=>{limit=24;search()};
 search();
}

function translate(){
 $("app").innerHTML=intro("Luma16 / 03",t("对照翻译","Translation desk"),t("仅支持已收录的例句和受控句型。可以从三种语言中的任何一种开始。","Use a parallel example or a supported pattern in any of the three languages."))+
 '<form id="xform" class="tabs"><select id="src" aria-label="Source"><option value="zh">中文</option><option value="en">English</option><option value="luma">Luma16</option></select>'+
 '<input id="phrase" aria-label="Sentence" required>'+button("go",t("翻译","Translate"),"primary")+'</form><div id="hits" aria-live="polite"></div>'+
 '<div class="row section"><h2>'+t("试试这些句子","More to try")+'</h2></div><div id="try" class="row"></div>';
 $("src").value=lang;
 function run(){
   const k=$("src").value;
   const norm=s=>k==="luma"?s:s.trim().toLowerCase().replace(/[.!?。！？]+$/u,"");
   const key=norm($("phrase").value), hits=new Map();
   for(const list of [examples,rules])for(const r of list){
     if(norm(r[k])===key&&!hits.has(r.luma)) hits.set(r.luma,r);
   }
   $("hits").innerHTML=[...hits.values()].map(r=>'<div class="panel stack"><div><span class="tag">'+
    (r.hex?t("对照语料","Corpus"):t("规则生成","Rule"))+'</span></div><h2>'+r.luma+'</h2><div>'+r.zh+'</div><div>'+r.en+'</div></div>').join("");
   if(!hits.size)$("hits").textContent=t("暂未覆盖这句话。试试下面的例句，或在词典里查单词。","No supported match. Try a sample below or look up a word.");
 }
 function choose(){
   const k=$("src").value;
   $("try").replaceChildren();
   for(const i of [0,20,35,40,50,60]){
     const b=document.createElement("button");
     b.textContent=examples[i][k];b.onclick=()=>{$("phrase").value=b.textContent;run()};
     $("try").append(b);
   }
   $("phrase").value=examples[0][k];run();
 }
 $("src").onchange=choose;
 $("xform").onsubmit=e=>{e.preventDefault();run()};
 choose();
}

function lab(i,form){
 const codec=createCodec(window.LUMA);
 $("app").innerHTML=intro("Luma16 / 04",t("声音与编码","Sound and code"),t("输入自己的句子，试试末尾的 u ka 和 ka 有什么区别。","Try changing the final u ka to ka and inspect the question scope."))+
 '<div class="board"><div class="panel stack"><h2>'+t("实时语法分析","Live grammar")+'</h2><select id="sample" aria-label="Example">'+examples.map((r,j)=>'<option value="'+j+'">'+r.luma+'</option>').join("")+'</select>'+
 '<form class="stack" id="parseForm"><input id="edit" aria-label="Luma16" spellcheck="false" autocomplete="off" autocapitalize="none"><div class="row">'+button("runparse",t("分析并编码","Parse and encode"),"primary")+'</div></form>'+
 '<label for="frame">HEX</label><textarea id="frame" rows="3" spellcheck="false"></textarea>'+button("decode",t("从字节还原","Decode bytes"))+
 '<div id="syntax" class="stack" aria-live="polite"></div></div>'+
 '<div class="panel stack"><h2>'+t("60 个音节","60 syllables")+'</h2><p>'+t("点音节单独听。勾选重复后，点任意音节循环跟读。","Tap a syllable. Enable repeat to practise it in a loop.")+'</p>'+
 '<div class="row">'+button("playSeries",t("顺序播放","Play all"),"primary")+'<select id="rate" aria-label="Playback speed"><option value="1">1×</option><option value="0.85">0.85×</option><option value="0.7">0.7×</option></select>'+
 '<label><input type="checkbox" id="repeatSound"> '+t("重复","Repeat")+'</label></div><output id="nowSound" aria-live="polite">—</output>'+
 '<div class="sound">'+sounds.map(s=>'<button type="button" id="sound-'+s+'" data-sound="'+s+'">'+s+'</button>').join("")+'</div>'+
 '<small>'+t("合成示范音 · a、e、i、o、u 都是单元音，保持口型，不滑向另一个音。","Synthetic drill · Hold each vowel steady without a glide.")+'</small></div></div>';
 if(form===undefined)$("playSeries").closest(".panel").classList.add("voice-first");
 speech.setup();
 const el=(tag,value,cls="")=>{
   const n=document.createElement(tag);
   n.textContent=value;n.className=cls;return n;
 };
 function inspect(fromHex){
   const panel=$("syntax");panel.replaceChildren();
   try{
     const text=fromHex?codec.decode($("frame").value):$("edit").value;
     const tree=codec.parse(text), hex=codec.encode(text);
     $("edit").value=text;$("frame").value=hex.match(/../g).join(" ");
     const match=examples.find(r=>r.luma===text)||rules.find(r=>r.luma===text);
     if(match)panel.append(el("b",match[lang]));
     const chips=el("div","","row");
     for(const w of text.split(" "))chips.append(el("span",w+" · "+(byForm.get(w)?.[lang]||"literal"),"tag"));
     panel.append(chips,el("small","UTF-8 · "+new TextEncoder().encode(text).length+" B    Luma16 · "+hex.length/2+" B"),el("pre",JSON.stringify(tree,null,2)));
   }catch(e){
     if(!fromHex)$("frame").value="";
     panel.append(el("p",t("无法解析，请检查词形或语序。","Check the input. ")+e.message,"error"));
   }
 }
 $("sample").value=String(Number.isInteger(i)&&examples[i]?i:examples.findIndex(r=>r.luma==="yu sena ke ta ama mi u ka"));
 $("sample").onchange=()=>{$("edit").value=examples[Number($("sample").value)].luma;inspect(false)};
 $("parseForm").onsubmit=e=>{e.preventDefault();inspect(false)};
 $("decode").onclick=()=>inspect(true);
 $("sample").onchange();
 if(Object.hasOwn(window.LUMA.drills,form)){
   $("edit").value=window.LUMA.drills[form];inspect(false);
 }
}
function route(){
 speech.stop();
 stopStudyAudio();
 const [page,id]=location.hash.slice(1).split("/");
 const tab=Object.hasOwn(tabs,page)?page:"learn";
 $("nav").innerHTML=Object.entries(tabs).map(([key,n])=>'<a href="#'+key+'" class="'+(key===tab?"active":"")+'">'+t(...n)+'</a>').join("");
 $("lang").textContent=t("EN","中文");
 document.documentElement.lang=t("zh-CN","en");
 if(tab==="words")wordList();
 else if(tab==="translate")translate();
 else if(tab==="study")study();
 else if(tab==="lab")lab(Number(id),id);
 else learn();
 window.scrollTo(0,0);
}
$("lang").onclick=()=>{lang=t("en","zh");save("lang",lang);route()};
window.onhashchange=route;
route();
