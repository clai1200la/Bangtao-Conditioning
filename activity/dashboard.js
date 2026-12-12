const $ = selector => document.querySelector(selector)
const pages = {dad:['Dad’s workouts','../dad/'],lina:['Lina’s workouts','../lina/'],main:['Main program','../']}
const requested = new URLSearchParams(location.search).get('page')
const page = Object.hasOwn(pages,requested) ? requested : 'dad'
const key = 'conditioning_visits_v1_' + page
const shared = location.hash.length > 1
const format = t => new Date(t).toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'})
const day = t => {
  const d = new Date(t)
  return Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()) / 86400000
}
const weekday = t => new Date(t*86400000).toLocaleDateString('en',{weekday:'short',timeZone:'UTC'})

function snapshot(){
  const now = Date.now()
  const data = JSON.parse(localStorage.getItem(key) || 'null')
  const today = day(now)
  const counts = Array(30).fill(0)
  for(const time of data?.visits || []){
    const index = 29 - (today-day(time))
    if(index>=0 && index<30) counts[index]++
  }
  return {page,now,today,last:data?.last || 0,counts}
}

function readLink(){
  const data = JSON.parse(atob(location.hash.slice(1)))
  if(data.page!==page || !Number.isSafeInteger(data.now) || data.now<1 || data.now>8640000000000000 ||
     !Number.isSafeInteger(data.last) || data.last<0 || data.last>data.now ||
     !Number.isInteger(data.today) || Math.abs(data.today-day(data.now))>2 ||
     !Array.isArray(data.counts) || data.counts.length!==30 ||
     !data.counts.every(n=>Number.isSafeInteger(n) && n>=0 && n<=1000)) throw Error()
  return data
}

function render(){
  const [name,path] = pages[page]
  $('#back').textContent = shared ? 'View this browser’s activity' : '← Back to '+name
  $('#back').href = shared ? '?page='+page : path
  $('nav').hidden = shared
  $('nav a[href="?page='+page+'"]').setAttribute('aria-current','page')
  $('#info').textContent = ''
  try{
    const data = shared ? readLink() : snapshot()
    const paused = !shared && localStorage.getItem(key+'_off')
    $('section').hidden=false
    $('h2').textContent=name
    $('#mode').textContent=shared?'Snapshot':paused?'Paused':'This browser'
    if(shared) $('#scope').textContent='Shared snapshot from '+format(data.now)+'. Counts use the sender’s calendar days.'
    $('#last').textContent=data.last?'Last activity · '+format(data.last):'No recorded visits yet'
    const sum = values => values.reduce((a,b)=>a+b,0)
    const week=data.counts.slice(-7)
    $('#week').textContent=sum(week)
    $('#month').textContent=sum(data.counts)
    $('#days').textContent=data.counts.filter(Boolean).length
    $('#plot').replaceChildren()
    week.forEach((value,i)=>{
      const column=document.createElement('div')
      const bar=document.createElement('div')
      bar.className='bar'
      bar.style.setProperty('--fill',100*value/Math.max(1,...week)+'%')
      column.append(String(value),bar,weekday(data.today-6+i))
      $('#plot').append(column)
    })
    $('#controls').hidden=shared
    $('#toggle').textContent=paused?'Resume counting':'Pause counting'
    $('#clear').hidden=!data.last
  }catch{
    $('section').hidden=$('#controls').hidden=true
    $('#info').textContent=shared?'This snapshot link is incomplete or invalid.':'Visit data unavailable. Check browser storage permissions.'
  }
}
$('#toggle').onclick=()=>{
  if(localStorage.getItem(key+'_off')) localStorage.removeItem(key+'_off')
  else localStorage.setItem(key+'_off','1')
  render()
}
$('#clear').onclick=()=>{
  if(confirm('Clear only the visit statistics for '+pages[page][0]+' in this browser? Workout records will stay saved.')){
    localStorage.removeItem(key)
    render()
  }
}
$('#share').onclick=async()=>{
  const url = new URL(location.pathname,location.origin)
  url.searchParams.set('page',page)
  url.hash=btoa(JSON.stringify(snapshot()))
  try{
    if(navigator.share) return await navigator.share({title:pages[page][0]+' · Page activity',url:url.href})
    await navigator.clipboard.writeText(url.href)
    $('#info').textContent='Snapshot link copied. Send it to anyone you want to see these stats.'
  }catch(error){
    if(error.name!=='AbortError')prompt('Copy this snapshot link',url.href)
  }
}
window.addEventListener('storage',render)
window.addEventListener('pageshow',render)
window.addEventListener('hashchange',()=>location.reload())
render()
