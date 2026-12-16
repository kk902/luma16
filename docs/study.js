"use strict";
// Runs entirely on-device. Callbacks run only after app.js initializes its data.
let studyClip;
function stopStudyAudio(){
  if(studyClip){studyClip.pause();studyClip=null}
}
function shuffled(values){
  const copy=[...values];
  for(let i=copy.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    [copy[i],copy[j]]=[copy[j],copy[i]];
  }
  return copy;
}
function study(){
  stopStudyAudio();
  const tasks={
    listen:[t("近音听辨","Listening"),t("听合成录音，选择对应的拼写。系统随机分配一组对照音。","Listen, then choose the spelling. One sound set is randomly assigned.")],
    compose:[t("复合词猜义","Compound meanings"),t("根据词根猜含义。请在学习这些复合词前尝试。","Infer the meaning from component hints before studying these compounds.")],
    recall:[t("即时记忆","Immediate recall"),t("学习八组词义，随后回忆。学习期间可自行控制时间。","Review eight words at your own pace, then try to recall them.")]
  };
  $("app").innerHTML=intro("Luma16 / 05",t("测一测","Test yourself"),t("每轮 8 题，完成后揭晓答案。结果只保留在本页，可自愿下载。","Eight trials per session. Answers are revealed at the end. Results stay here unless you download them."))+
    '<section id="trial" class="panel stack">'+Object.entries(tasks).map(([id,[title,info]])=>
      '<div class="row">'+button(id,title,"primary")+'<span>'+info+'</span></div>').join("")+'</section>';
  for(const task of Object.keys(tasks))$(task).onclick=()=>run(task);
  function run(task){
    const listening=task==="listen", recall=task==="recall";
    const arm=listening?(Math.random()<.5?"a":"b"):"standard";
    const session={schema:"luma-study/1",task,arm,lang,trials:[]};
    if(listening)session.audio="kokoro-sara-1";
    const bank=words.filter(w=>w.kind==="noun" && (w.form.includes("-")===!recall));
    const deck=listening?shuffled(window.LUMA.listening).map(row=>{
      const pair=[row[arm+"1"],row[arm+"2"]];
      return {answer:shuffled(pair)[0], choices:shuffled(pair)};
    }):shuffled(bank).slice(0,8).map(w=>{
      const distractors=shuffled(bank).filter(v=>v[lang]!==w[lang]).slice(0,3);
      return {answer:w.form,choices:shuffled([w,...distractors]).map(v=>v.form)};
    });
    const label=w=>listening?w:byForm.get(w)[lang];
    const start=performance.now();
    if(recall){
      $("trial").innerHTML='<div class="grid">'+shuffled(deck).map(x=>'<div class="word"><b>'+x.answer+'</b>'+label(x.answer)+'</div>').join("")+'</div>'+button("begin",t("开始回忆","Begin recall"),"primary");
      $("begin").onclick=()=>{session.study_ms=Math.round(performance.now()-start);next()};
    }else next();
    function next(){
      stopStudyAudio();
      const n=session.trials.length;
      if(n===8)return finish();
      const {answer,choices}=deck[n];
      const hint=task==="compose"?answer.split("-").map(label).join(" + "):"";
      $("trial").innerHTML='<div class="kicker">'+tasks[task][0]+' · '+(n+1)+' / 8</div><progress max="8" value="'+n+'"></progress>'+
        (listening?button("play",t("播放录音","Play clip"),"primary"):'<h2>'+answer+'</h2><p>'+hint+'</p>')+
        '<div class="options">'+choices.map((w,i)=>button("choice"+i,label(w))).join("")+'</div><p id="notice" role="status"></p>';
      let since=performance.now();
      if(listening){
        const clip=studyClip=new Audio("drill/"+answer+".wav?v=sara1");
        clip.onended=()=>{
          if(studyClip!==clip)return;
          since=performance.now();
          choices.forEach((w,i)=>$("choice"+i).disabled=false);
        };
        $("play").onclick=async()=>{
          clip.currentTime=0;
          try{await clip.play()}catch{if($("notice"))$("notice").textContent=t("播放失败，请重新加载。","Audio unavailable. Reload to retry.")}
        };
      }
      choices.forEach((choice,i)=>{
        const el=$("choice"+i);
        el.disabled=listening;
        el.onclick=()=>{
          session.trials.push({item:answer,choice,ms:Math.round(performance.now()-since)});
          next();
        };
      });
    }
    function finish(){
      const count=session.trials.filter(r=>r.item===r.choice).length;
      $("trial").innerHTML='<h2>'+tasks[task][0]+' · '+count+' / 8</h2>'+
        session.trials.map(r=>'<div class="row"><b>'+(r.item===r.choice?"✓":"×")+' '+r.item+'</b> '+label(r.item)+(r.item===r.choice?"":' <small>'+t("你选了 ","You chose ")+label(r.choice)+'</small>')+'</div>').join("")+
        '<div class="row">'+button("download",t("下载本轮 JSON","Download JSON"),"primary")+button("reset",t("返回","Back"))+'</div>';
      $("reset").onclick=study;
      $("download").onclick=()=>{
        const a=document.createElement("a");
        a.href=URL.createObjectURL(new Blob([JSON.stringify(session)],{type:"application/json"}));
        a.download="luma-"+task+".json";a.click();
        setTimeout(()=>URL.revokeObjectURL(a.href),1000);
      };
    }
  }
}
