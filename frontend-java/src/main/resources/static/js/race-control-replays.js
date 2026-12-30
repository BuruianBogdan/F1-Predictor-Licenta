/* Verified archive navigation is independent of the selected live connection. */
(function(scope){
  const integer=x=>Number.isInteger(Number(x))&&Number(x)>0;
  function origin(value){return value&&integer(value.race_id)&&integer(value.session_key)?{race_id:Number(value.race_id),session_key:Number(value.session_key)}:null;}
  function url(row,standalone=false,mode='REPLAY',back=null){if(!origin(row))throw new Error('Invalid replay identity');const q=new URLSearchParams({session:String(row.session_key),mode,autostart:'true'});if(standalone)q.set('standalone','true');if(mode==='REPLAY')q.set('paused','true');const saved=origin(back);if(saved){q.set('return_race',saved.race_id);q.set('return_session',saved.session_key);}return `/race-control/${Number(row.race_id)}?${q}`;}
  class Navigation{
    constructor(root,getContext){this.root=root;this.getContext=getContext;this.dialog=document.getElementById('replay-dialog');this.back=null;const query=new URLSearchParams(location.search);try{this.back=origin({race_id:query.get('return_race'),session_key:query.get('return_session')})||origin(JSON.parse(sessionStorage.getItem('rc-return-live')||'null'));}catch{}
      document.getElementById('replay-open').addEventListener('click',()=>this.open());document.getElementById('replay-close').addEventListener('click',()=>this.dialog.close());document.getElementById('return-live').addEventListener('click',()=>this.returnLive());if(this.back)this.load(false);
    }
    save(){try{if(this.back)sessionStorage.setItem('rc-return-live',JSON.stringify(this.back));else sessionStorage.removeItem('rc-return-live');}catch{}}
    async open(){const c=this.getContext();if(c.mode==='LIVE'&&c.session?.live_allowed){this.back=origin({race_id:c.raceId,session_key:c.session.session_key});this.save();}this.dialog.showModal();await this.load(true);}
    async load(show){const state=document.getElementById('replay-status'),rows=document.getElementById('replay-sessions');if(show){state.textContent='Checking verified complete archives…';rows.replaceChildren();}
      const q=this.back?`?return_race=${this.back.race_id}&return_session=${this.back.session_key}`:'';const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);
      try{const response=await fetch(`/race-control/api/${this.root.dataset.raceId}/replays${q}`,{signal:controller.signal});const body=await response.json();if(!response.ok)throw new Error(body.error?.message||'Archive list unavailable');this.validBack=origin(body.return_live);document.getElementById('return-live').hidden=!this.validBack||this.getContext().mode==='LIVE'||new URLSearchParams(location.search).get('mode')==='LIVE';if(this.back&&!this.validBack){this.back=null;this.save();}
        if(!show)return;state.textContent=body.sessions.length?'Choose a completed session. Current-weekend archives appear first.':'No verified complete archive is saved for these sessions. Use Calendar to load another historical weekend.';
        for(const r of body.sessions){const a=document.createElement('a');a.className='rc-replay-choice';a.href=url(r,this.root.dataset.standalone==='true','REPLAY',this.validBack);const title=document.createElement('strong');title.textContent=`${r.same_weekend?'THIS WEEKEND · ':''}${r.race_name} · ${r.code}`;const detail=document.createElement('span');detail.textContent=`${r.session_name} · ${new Date(r.date_start).toLocaleString()} · ${r.provider} · ${r.drivers} drivers · verified archive`;a.append(title,detail);rows.append(a);}
      }catch(e){this.validBack=null;document.getElementById('return-live').hidden=true;if(show)state.textContent=e.name==='AbortError'?'Archive lookup timed out. Retry or use Calendar.':e.message;}finally{clearTimeout(timer);}
    }
    async returnLive(){await this.load(false);if(this.validBack)location.assign(url(this.validBack,this.root.dataset.standalone==='true','LIVE'));else{const message='The original live session could not be confirmed as available. Choose a replay or Calendar.';document.getElementById('replay-status').textContent=message;const notice=document.getElementById('rc-notice');notice.textContent=message;notice.dataset.error='true';}}
  }
  const api={origin,url,Navigation};scope.RaceControlReplays=api;if(typeof module!=='undefined')module.exports=api;
})(globalThis);
