const chapters=[
  ['The New Recruit','At the courtyard gate, a Shih Tzu in a black gat hands Lina a scroll. Master Benny, a warrior from Joseon, has chosen her for the Royal Guard. The scroll lists three training days. The fourth line is a paw print in sweet potato ink.','“Begin with one good rep. I began with sit.”'],
  ['The Student of Discipline','Beside the lotus pond, Benny paints the same bamboo leaf every morning. Lina asks how he gets the curve just right. He lifts a stack of crooked leaves from under his cushion.','“Discipline is returning to the brush, even when the blanket is warm.”'],
  ['The Rising Warrior','Halfway up the mountain, Lina notices Benny has stopped. He points back down the steps. The training hall is a speck among the trees. She hadn’t noticed how far they’d climbed.','“Look back once in a while, Lina. And check that I haven’t dropped my lunch.”'],
  ['The Royal Guard','At the palace gates, Benny opens his travel pouch. Inside lies a gold seal engraved with twelve small paw prints. Three more days of practice and the seal will be Lina’s.','“A good guard knows when to rest. I’ve studied this for years.”']
]
function journeyLevel(){
  const next=chapters.findIndex((_,i)=>!days.every((_,d)=>done(d,i+1)))
  return next===-1?4:next
}
function storyLink(){
  const level=journeyLevel(), i=Math.min(level,3)
  return `<button class="storyLink" data-do="story"><img src="art/chapter${i}.webp" alt="">
    <span><small>${level===4?'Royal seal earned':'Chapter '+(i+1)+' of 4'} · Benny’s journey</small>
    <strong>${chapters[i][0]}</strong></span><span>Read story →</span></button>`
}
function story(){
  const level=journeyLevel()
  return `<div class="single">${btn('home','← Workouts')}<h1>Benny’s journey</h1>
    <p>Lina’s road to the Royal Guard takes four training weeks. Finish each week’s three different days to unlock the next chapter and Benny’s new robes. Rest whenever you need to.</p>
    ${chapters.map(([name,text,line],i)=>{
      const earned=i<level, active=i===level
      const count=days.filter((_,d)=>done(d,i+1)).length
      return `<article class="chapter ${active?'current':''}">
        ${i<=level?`<img src="art/chapter${i}.webp" alt="Master Benny at the ${['courtyard gate','lotus pond','mountain steps','royal palace'][i]}">`:''}
        <div class="body"><small>Week ${i+1} · ${earned?'Complete ✓':active?count+' of 3 days':'Locked'}</small>
        <h3>${name}</h3>${i<=level?`<p>${i===3&&earned?'Benny presses his gold seal onto Lina’s scroll. Twelve paw prints glint in the evening sun. “Welcome to the Royal Guard, Lina.” He bows so deeply his hat falls off.':text}</p><em>${i===3&&earned?'“Your first duty is to choose our victory snack.”':line}</em>${btn('report-'+(i+1),'Week '+(i+1)+' report →','wide secondary')}`:''}</div>
      </article>`
    }).join('')}</div>`
}

let reportWeek
function report(w){
  const logs=state.logs.filter(l=>l.week===w)
  const results=logs.flatMap(l=>l.results)
  const minutes=seconds=>Math.round(seconds/60)
  const total=minutes(logs.reduce((n,l)=>n+l.seconds,0))
  const stairs=minutes(results.reduce((n,r)=>n+(r.id===15?r.seconds:0),0))
  const count=new Set(logs.map(l=>l.day)).size
  const best=(list,id)=>list.reduce((max,r)=>r.id===id&&r.weight>max?r.weight:max,0)
  const before=state.logs.filter(l=>l.week<w).flatMap(l=>l.results)
  const gains=moves.flatMap((m,id)=>{
    const prior=best(before,id), now=best(results,id)
    return prior&&now>prior?[`${m.name} · ${prior} → ${now} lb`]:[]
  })
  return `<section class="panel report">
    <div class="row between"><h3>Weekly report</h3><select id="reportWeek" aria-label="Report week">${options([1,2,3,4],w,'Week ')}</select></div>
    <p>${count} of 3 days complete</p>
    <div class="stats">${[[logs.length,'Workouts'],[total,'Total min'],[stairs,'Stair min']].map(([n,text])=>`<div><b>${n}</b>${text}</div>`).join('')}</div>
    ${gains.length?`<p>New weight bests compared with earlier weeks</p>${gains.join('<br>')}`:''}
    ${coach(count===3?5:4,['The scroll is ready whenever you are.','One paw print on the scroll. Take a day to recover.','Two days down. You’re getting good at coming back.','All three days complete. My apprentice has earned a bow.'][count])}
  </section>`
}
