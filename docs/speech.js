"use strict";
// Reuse one media element so that taps, repeats and page changes never overlap.
const speech = (() => {
  const player = new Audio();
  let ticket = 0;
  let timer;
  let owner = null;
  let speed = 1;
  function stop(){
    ticket++;
    clearTimeout(timer);
    player.pause();
    player.onended = player.onerror = null;
    if(owner) owner.classList.remove("playing");
    owner = null;
    const control = document.getElementById("playSeries");
    if(control) control.textContent = t("顺序播放","Play all");
  }
  function play(sequence, status, control, repeat=false, series=false){
    stop();
    const id=ticket;
    let index=0;
    const failed=()=>{
      if(id!==ticket)return;
      stop();
      status.textContent=t("未能播放，请点按重试。","Could not play. Tap to retry.");
    };
    const next=async()=>{
      if(id!==ticket)return;
      if(index===sequence.length){
        if(repeat)index=0;
        else {stop();return}
      }
      const syllable=sequence[index++];
      if(owner)owner.classList.remove("playing");
      owner=control || document.getElementById("sound-"+syllable);
      if(owner)owner.classList.add("playing");
      status.textContent=syllable+"  /"+syllable.replace("y","j")+"/";
      player.src="sounds/"+syllable+".wav?v=phones2";
      player.defaultPlaybackRate=speed;
      player.playbackRate=speed;
      player.preservesPitch=true;
      player.onerror=failed;
      player.onended=()=>{
        if(id!==ticket)return;
        if(index===sequence.length&&!repeat){stop();return}
        timer=setTimeout(next,series?(index%5===0?750:350):repeat?460:60);
      };
      try{await player.play()}catch{failed()}
    };
    next();
  }
  function setup(){
    const status=$("nowSound"), all=$("playSeries");
    $("rate").value=String(speed);
    $("rate").onchange=()=>{
      speed=Number($("rate").value);
      player.defaultPlaybackRate=player.playbackRate=speed;
    };
    document.querySelectorAll("[data-sound]").forEach(el=>{
      el.onclick=()=>{
        play([el.dataset.sound],status,null,$("repeatSound").checked);
        all.textContent=t("停止","Stop");
      };
    });
    $("repeatSound").onchange=stop;
    all.onclick=()=>{
      if(owner){stop();return}
      play(sounds,status,null,false,true);
      all.textContent=t("停止","Stop");
    };
  }
  function bindWord(form){
    const el=$("listenWord");
    el.onclick=()=>{
      if(owner===el){stop();return}
      const segments=form.match(/[ptkmnslwyhf]?[aeiou]/g);
      play(segments,$("wordSound"),el);
    };
  }
  return {setup,stop,bindWord};
})();
window.addEventListener("pagehide",speech.stop);
