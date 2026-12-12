const key = 'lina_workouts_v1'
const main = document.querySelector('main')
const modal = document.querySelector('dialog')
const $ = selector => document.querySelector(selector)
const paw = '<svg viewBox="0 0 32 32" aria-hidden="true" fill="currentColor"><ellipse cx="5" cy="13" rx="3.4" ry="4.7" transform="rotate(-22 5 13)"/><ellipse cx="12" cy="7" rx="3.5" ry="5"/><ellipse cx="21" cy="7" rx="3.5" ry="5"/><ellipse cx="27" cy="13" rx="3.4" ry="4.7" transform="rotate(22 27 13)"/><path d="M5 25C5 21 11 14 16 14S27 21 27 25C27 32 20 28 16 28S5 32 5 25"/></svg>'
const icon = path => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${path}"/></svg>`
$('#logo').innerHTML=paw
$('.tabs button').insertAdjacentHTML('afterbegin',icon('M3 9v6m3-9v12m12-12v12m3-9v6M6 12h12'))
$('.tabs button:last-child').insertAdjacentHTML('afterbegin',icon('M4 20V12m7 8V4m7 16V8'))
$('nav button:last-child[aria-label]').innerHTML=icon('M3 6h10m4 0h4M3 18h4m4 0h10M17 6a2 2 0 1 0-4 0 2 2 0 1 0 4 0M11 18a2 2 0 1 0-4 0 2 2 0 1 0 4 0')
const timeIcon=icon('M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2')
const btn=(action,label,cls='')=>`<button class="${cls}" data-do="${action}">${label}</button>`
const clock=seconds=>[Math.floor(seconds/60), seconds%60].map(n=>String(n).padStart(2,'0')).join(':')
const date=t=>new Date(t).toLocaleDateString(undefined,{month:'short',day:'numeric'})
const options=(values,current,prefix='',suffix='')=>values.map(v=>`<option value="${v}" ${current===v?'selected':''}>${prefix}${v}${suffix}</option>`).join('')
const coach=(pose,line)=>`<aside><img src="art/dog${pose}.webp" alt="Master Benny in his gat and hanbok"><div><small>Master Benny</small>${line}</div></aside>`
const defaults=()=>({week:1,logs:[],rest:60,sound:true,session:null})
let state=JSON.parse(localStorage.getItem(key)||'null') || defaults()
let page='home', selected, audio, lock
const save=()=>localStorage.setItem(key,JSON.stringify(state))
const done=(day,w=state.week)=>state.logs.some(l=>l.day===day && l.week===w)
const current=()=>state.session
const steps=()=>sequence(current().day,current().sets)
const step=()=>steps()[current().results.length]
const remaining=t=>t.end ? Math.max(0,Math.ceil((t.end-Date.now())/1000)) : t.left
const elapsed=s=>s.seconds+(s.since?Math.max(0,Math.floor((Date.now()-s.since)/1000)):0)
const weekly=()=>`<select aria-label="Training week" id="week">${options([1,2,3,4],state.week,'Week ',' of 4')}</select>`
const title=(d)=>days[d][0]
const last=id=>current().results.findLast(r=>r.id===id) || state.logs.flatMap(l=>l.results).findLast(r=>r.id===id)
function home(){
  const count=days.filter((_,i)=>done(i)).length
  const s=current()
  return `<section class="hero">
    <small>Master Benny’s training hall</small>
    <h1>Hi, Lina!</h1>
    <p>${['Every master was once a beginner. Even I had to learn to sit.','One day down. Quiet effort makes a strong recruit.','Two days down. Even a mountain is climbed one paw at a time.','Three days complete. You have earned a very fine nap.'][count]}</p>
    <div class="row stamps">${days.map((_,i)=>`<span class="${done(i)?'earned':''}">${paw}</span>`).join('')} ${count} of 3 this week</div>
  </section>
  ${storyLink()}
  ${s?`<div class="panel"><b>Week ${s.week} · ${title(s.day)}</b><div class="row">${btn('resume','Resume workout','primary')}${btn('end','Discard')}</div></div>`:''}
  <div class="between row heading"><h2>This week’s workouts</h2>${weekly()}</div>
  <div class="grid">${days.map(([name,area,groups],i)=>`<article>
    <div class="cover"><img src="art/day${i}.webp" alt=""><small>Day ${i+1}${done(i)?' ✓':''}</small></div>
    <div class="body"><h3>${name}</h3><p>${area}</p>
    <div class="row meta">${timeIcon} 40–50 min <span>·</span> ${groups.flat().length} moves + stairs</div>
    ${btn('view-'+i,done(i)?'Repeat workout →':'View workout →','wide primary')}</div>
  </article>`).join('')}</div>
  <div class="panel">${coach(4,'I’m Master Benny, a warrior from Korea’s Joseon dynasty. You’re my new recruit, Lina. We train three days a week, with a day off between sessions. I take rest very seriously.')}</div>`
}
function overview(){
  const groups=days[selected][2]
  return `<div class="single">${btn('home','← Workouts')}
  <h1>${title(selected)}</h1><p>Week ${state.week} · Day ${selected+1} · 40–50 min</p>
  ${coach(1,focusTips[state.week-1])}
  <div class="panel">${groups.map(group=>`<div class="group">${group.length>1?'<small>Pair · alternate without rest</small>':''}${group.map(id=>{
    const m=moves[id]
    return `<div class="row between"><button data-do="guide-${id}">${m.name} ↗</button><span>3 × ${m.target}${m.sided?' each':m.timed?'s':''}</span></div>`
  }).join('')}</div>`).join('')}
  <div class="row between group">${btn('guide-15','Stair machine ↗')}<span>20 min</span></div>
  <p>Tap a move for form tips. Rest ${state.rest}s after each set, pair or both sides. Use light weights. Stop if anything hurts.</p>
  ${current()?btn('resume','Resume '+title(current().day),'primary wide')+btn('end','Discard saved workout','wide'):btn('start-3','Start workout →','primary wide')}</div></div>`
}
function guide(id){
  const m=moves[id]
  return `<img class="move" src="art/move${id}.webp" alt="${m.name} form illustration">
  <ol>${m.guide.map(t=>`<li>${t}</li>`).join('')}</ol>
  <a target="_blank" rel="noopener" href="https://www.youtube.com/results?search_query=${encodeURIComponent(m.name+' beginner proper form tutorial')}">▶ Search YouTube for form videos ↗</a>`
}
function controls(t){
  return `<div class="ring"><strong id="countdown">${clock(remaining(t))}</strong></div>
  <div class="row center">${btn('toggle',t.end?'Pause':t.left===t.total?'Start timer':'Resume','secondary')}${btn('reset','Reset')}${t.rest?btn('add','+15s')+btn('more','+30s'):''}</div>`
}
function training(){
  const s=current(), t=s.timer, {id,round,side,pair}=step(), m=moves[id], prev=last(id)
  const index=s.results.length, all=steps()
  const next=all[index+1]
  const header=`<div class="single"><div class="row between">${btn('home','← Leave workout')}<b id="elapsed">${clock(elapsed(s))}</b></div>
    <progress value="${index}" max="${all.length}"></progress>`
  if(t?.rest) return header+`<div class="panel centered"><small>Recovery · ${title(s.day)}</small><h2>Rest, recruit</h2>
    ${controls(t)}
    ${coach(3,['Stillness is a skill. I practice it on the sofa.','Let your breath settle. The next set can wait.','A steady pace will take you farther than a hurried one.','You showed up. That was the hardest rep.'][index%4])}
    <p>Next · ${m.name} ${side} ${round?'· Set '+round:''}</p>
    ${btn('skip','Skip rest →','primary wide')}</div></div>`
  return header+`<div class="panel">
    <small>Day ${s.day+1} · ${id===15?'Cardio · 20 min':`Set ${round} of ${s.sets}${pair?' · Paired moves':''}`}</small>
    <h2>${m.name}${side?' · '+side:''}</h2>
    ${m.timed?controls(t):`<div class="row inputs">
    <label>Reps · aim for ${m.target}<input id="reps" inputmode="numeric" type="number" min="1" max="999" value="${s.reps??m.target}"></label>
    ${m.weighted?`<label>${[7,12,13].includes(id)?'lb per hand':'Weight (lb)'}<input id="weight" inputmode="decimal" type="number" min="0" max="9999" step="any" placeholder="Optional" value="${s.weight??prev?.weight??''}"></label>`:''}</div>`}
    ${btn('finish',id===15?'Finish workout ✓':side==='Left'?'Done · switch sides →':pair&&!step().rest?'Done · next move →':'Complete set ✓','primary wide')}
    <p>${next?'Next · '+(step().rest?'Rest, then ':'')+moves[next.id].name+' '+(next.side||''):'Keep a pace where you can talk.'}</p>
    ${id===15?coach(6,'One step at a time, Lina. I have four paws and still take it slowly.'):index===Math.floor(all.length/2)?coach(5,'Halfway, recruit. Notice how much you’ve already done.'):''}
    ${guide(id)}
  </div></div>`
}
function summary(l){
  const stairs=l.results.at(-1).seconds
  return `<p>${clock(l.seconds)} total · ${l.results.length-1} strength entries · ${clock(stairs)} stairs</p>`
}
function progressPage(){
  const logs=state.logs
  const records=new Map()
  for(const l of logs) for(const r of l.results) if(r.weight>0) records.set(r.id,Math.max(records.get(r.id)||0,r.weight))
  const complete=w=>days.every((_,i)=>done(i,w))
  return `<div class="single"><h1>My progress</h1>
  ${coach(4,logs.length?`${logs.length} workouts in the books. Progress is the habit of returning.`:'A blank scroll is a fine place to begin.')}
  ${report(reportWeek??logs.at(-1)?.week??state.week)}
  ${storyLink()}
  <section class="panel"><h3>Four-week calendar</h3>
  ${[1,2,3,4].map(w=>`<div class="row between group"><b>Week ${w}</b>${days.map((_,d)=>{
    const l=logs.find(l=>l.day===d&&l.week===w)
    return `<span class="${l?'badge':''}">${l?'✓ '+date(l.date):'Day '+(d+1)}</span>`
  }).join('')}</div>`).join('')}
  <div class="row badges">${[['First workout',logs.length],['Full week',[1,2,3,4].some(complete)],['12 sessions',logs.length>=12]].map(([label,earned])=>`<span class="${earned?'badge':''}">${earned?'✓ ':'○ '}${label}</span>`).join('')}</div></section>
  <section class="panel"><h3>Personal bests</h3>${Array.from(records,([id,n])=>`<p>${moves[id].name} · ${n} lb</p>`).join('')||'<p>Log a weight to see it here.</p>'}</section>
  <section class="panel"><h3>Workout history</h3>
  ${logs.slice().reverse().map(l=>`<details><summary>${date(l.date)} · Week ${l.week} · ${title(l.day)}</summary>${summary(l)}${l.results.map(r=>`<div>${moves[r.id].name} ${r.side||''} · ${r.reps?r.reps+' reps':clock(r.seconds)} ${r.weight?'· '+r.weight+' lb':''}</div>`).join('')}</details>`).join('')||'<p>No sessions yet.</p>'}</section></div>`
}
function render(){
  const l=state.logs.at(-1)
  main.innerHTML=page==='home'?home():page==='history'?progressPage():page==='story'?story():page==='view'?overview():page==='train'?training():
    `<div class="panel centered single"><img class="celebrate" src="art/dog7.webp" alt="Master Benny celebrating"><h1>Well done, Lina!</h1><h3>${title(l.day)} · Week ${l.week}</h3>${summary(l)}<p>You kept a promise to yourself. Even the royal court would bow to that.</p>${storyLink()}${btn('report-'+l.week,'Weekly report','primary wide')}${btn('home','Workouts')}</div>`
  document.querySelectorAll('.tabs button').forEach(b=>b.classList.toggle('active',b.dataset.do===(page==='history'?'history':'home')))
  if(page==='train'){markWorkout();wake()}
  else lock?.release()
  tick()
}
function navigate(to){
  page=to
  render()
  window.scrollTo(0,0)
}
function popup(content,cancel='Close'){
  modal.innerHTML=content+btn('close',cancel,'wide')
  modal.showModal()
}
function settings(){
  popup(`<h2>Settings</h2><label class="row between">Rest timer<select id="rest">${options([30,45,60,90],state.rest,'',' sec')}</select></label>
  <label class="row between">Timer sound & vibration<input type="checkbox" id="sound" ${state.sound?'checked':''}></label>
  <p>Lina’s progress lives in this browser on this device. Save a backup before switching devices or clearing data.</p>
  ${btn('backup','Download backup','primary wide')}<label class="file">Restore Lina’s backup<input type="file" accept=".json" id="restore"></label>
  ${btn('resetall','Reset all Lina data','wide')}`)
}
function resetPrompt(){
  popup(`<h2>Reset everything for Lina?</h2>
    <p>This permanently clears Lina’s workout history, unfinished workout, personal bests and settings in this browser. You’ll start at Week 1. Other programs stay unchanged.</p>
    ${btn('backup','Download history first','wide')}
    ${btn('erase','Reset all Lina data','secondary wide')}`,'Cancel')
}
function leavePrompt(destination){
  popup(`<h2>Leave this workout?</h2>
    <p>Discard this session to start fresh next time. Completed workouts will stay saved.</p>
    ${btn('discard-'+destination,'Discard & leave','primary wide')}
    ${btn('keep-'+destination,'Save for later','secondary wide')}`,'Keep working out')
}
function timer(total,rest=false){
  return {total,left:total,rest,end:rest?Date.now()+total*1000:0}
}
function pause(s){
  s.seconds=elapsed(s)
  s.since=0
  if(s.timer){
    s.timer.left=remaining(s.timer)
    s.timer.end=0
  }
}
function finish(){
  const s=current(), t=s.timer, item=step(), {id,side}=item
  const result={id,side}
  if(t) {
    result.seconds=t.total-remaining(t)
    if(!result.seconds) return alert('Start the timer first.')
    if(remaining(t)&&!confirm('Save '+clock(result.seconds)+' and finish early?')) return
  } else {
    if(!$('#reps').value||!$('#reps').reportValidity()||($('#weight')&&!$('#weight').reportValidity()))return
    result.reps=Number($('#reps').value)
    if($('#weight')?.value)result.weight=Number($('#weight').value)
  }
  s.results.push(result)
  delete s.reps
  delete s.weight
  if(id===15){
    state.logs.push({week:s.week,day:s.day,seconds:elapsed(s),date:Date.now(),results:s.results})
    if(days.every((_,i)=>done(i,s.week))&&s.week<4)state.week=s.week+1
    state.session=null
    reportWeek=s.week
    save()
    return navigate('complete')
  }
  s.timer=item.rest?timer(state.rest,true):null
  save()
  navigate('train')
}
function skip(){
  const m=moves[step().id]
  current().timer=m.timed?timer(m.target):null
  save()
  navigate('train')
}
async function wake(){
  if(!navigator.wakeLock||document.hidden||lock&&!lock.released)return
  try{ lock=await navigator.wakeLock.request('screen') }catch{}
}
function chime(){
  if(!state.sound)return
  navigator.vibrate?.(220)
  if(!audio)return
  const tone=audio.createOscillator(), volume=audio.createGain()
  tone.frequency.value=660
  volume.gain.value=.15
  volume.gain.exponentialRampToValueAtTime(.001,audio.currentTime+.7)
  tone.connect(volume).connect(audio.destination)
  tone.start()
  tone.stop(audio.currentTime+.7)
}
function tick(){
  if(page!=='train')return
  const s=current(), t=s.timer
  $('#elapsed').textContent=clock(elapsed(s))
  if(!t)return
  const left=remaining(t)
  $('#countdown').textContent=clock(left)
  $('.ring').style.setProperty('--pct',100*left/t.total+'%')
  if(!left&&t.end){
    t.end=t.left=0
    chime()
    if(t.rest)return skip()
    save()
    render()
  }
  if(!left)$('[data-do=toggle]').disabled=true
}
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden&&page==='train'){wake();tick()}
})
document.addEventListener('input',e=>{
  if(['reps','weight'].includes(e.target.id)){
    current()[e.target.id]=e.target.value
    save()
  }
})
document.addEventListener('change',async e=>{
  const el=e.target
  if(el.id==='reportWeek'){
    reportWeek=Number(el.value)
    render()
    return
  }
  if(el.id==='restore'&&el.files.length){
    try{
      const data=JSON.parse(await el.files[0].text())
      if(data.app!==key||!Array.isArray(data.logs))throw Error()
      const valid=(n,max)=>Number.isInteger(n)&&n>=0&&n<=max
      for(const l of data.logs){
        if(!valid(l.day,2)||!valid(l.week,4)||!l.week||!valid(l.date,8640000000000000)||!valid(l.seconds,1e9)||!Array.isArray(l.results)||l.results.at(-1)?.id!==15)throw Error()
        for(const r of l.results)if(!valid(r.id,15)||!['Left','Right','',undefined].includes(r.side)||!(r.weight===undefined||Number.isFinite(r.weight))||!valid(r.reps??0,999)||!valid(r.seconds??0,1200))throw Error()
      }
      if(confirm('Replace only Lina’s completed history with '+data.logs.length+' workouts?')){
        state.logs=data.logs
        save()
        modal.close()
        render()
      }
    }catch{alert('Could not restore this backup. Choose a Lina workout backup.')}
    return
  }
  if(el.id==='week'||el.id==='rest')state[el.id]=Number(el.value)
  else if(el.id==='sound')state.sound=el.checked
  else return
  save()
  if(page!=='train')render()
})
document.addEventListener('click',e=>{
  const button=e.target.closest('[data-do]')
  if(!button)return
  const [action,arg]=button.dataset.do.split('-')
  const s=current(), t=s?.timer
  if(window.AudioContext&&state.sound){
    audio??=new AudioContext()
    if(audio.state==='suspended')audio.resume().catch(()=>{})
  }
  switch(action){
    case 'home':case 'history':
      if(page==='train')return leavePrompt(action)
      return navigate(action)
    case 'discard':case 'keep':
      modal.close()
      if(action==='keep')pause(s)
      else state.session=null
      save()
      return navigate(arg)
    case 'resetall':return resetPrompt()
    case 'erase':
      modal.close()
      state=defaults()
      reportWeek=undefined
      localStorage.removeItem(key)
      navigate('home')
      return popup('<h2>Ready for Week 1</h2><p>Lina’s data has been reset in this browser.</p>')
    case 'story':return navigate('story')
    case 'report':reportWeek=Number(arg);return navigate('history')
    case 'view':selected=Number(arg);return navigate('view')
    case 'guide':return popup('<h2>'+moves[arg].name+'</h2>'+guide(Number(arg)))
    case 'close':return modal.close()
    case 'settings':return settings()
    case 'backup':{
      const a=document.createElement('a')
      a.href=URL.createObjectURL(new Blob([JSON.stringify({app:key,logs:state.logs})],{type:'application/json'}))
      a.download='lina-history.json'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),1000)
      return
    }
    case 'start':
      state.session={week:state.week,day:selected,sets:3,results:[],seconds:0,since:Date.now()}
      save()
      return navigate('train')
    case 'resume':
      s.since ||= Date.now()
      save()
      return navigate('train')
    case 'end':
      if(!confirm('Discard this unfinished session? Completed workouts will stay saved.'))return
      state.session=null
      save()
      return navigate('home')
    case 'finish':return finish()
    case 'skip':return skip()
    case 'toggle':
      if(t.end){t.left=remaining(t);t.end=0}
      else t.end=Date.now()+t.left*1000
      break
    case 'reset':s.timer=timer(t.rest?state.rest:moves[step().id].target,t.rest);break
    case 'add':case 'more':{
      const extra=action==='add'?15:30
      t.total+=extra
      if(t.end)t.end+=extra*1000
      else t.left+=extra
      break
    }
    default:return
  }
  save()
  render()
})
// Keep the browser Back button on the same exit flow as the workout controls.
function markWorkout(){
  if(!history.state?.linaWorkout)history.pushState({linaWorkout:true},'')
}
window.addEventListener('popstate',()=>{
  if(page!=='train')return
  markWorkout()
  if(modal.open)modal.close()
  else leavePrompt('home')
})
window.addEventListener('storage',event=>{
  if(event.key===key && event.newValue===null)location.reload()
})
if(current()?.since)page='train'
render()
if(new URLSearchParams(location.search).get('reset')==='lina'){
  history.replaceState(history.state,'',location.pathname)
  resetPrompt()
}
setInterval(tick,250)
