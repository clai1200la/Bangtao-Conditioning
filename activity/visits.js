(() => {
  const page = document.currentScript.dataset.page
  if (!['dad','lina','main'].includes(page) || window.top !== window) return
  const key = 'conditioning_visits_v1_' + page
  const minute = 60000
  let checked = 0
  function record(force = false) {
    const now = Date.now()
    if (document.hidden || (!force && now - checked < minute)) return
    checked = now
    try {
      if (localStorage.getItem(key + '_off')) return
      const saved = JSON.parse(localStorage.getItem(key) || 'null')
      const visits = (saved?.visits || []).filter(t => t > now - 30 * 86400000)
      if (!saved || now - saved.last >= 30 * minute) visits.push(now)
      localStorage.setItem(key, JSON.stringify({last:now, visits}))
    } catch {
      // Storage restrictions must never prevent a workout.
    }
  }
  record(true)
  document.addEventListener('visibilitychange', () => record(true))
  window.addEventListener('pageshow', () => record(true))
  for (const type of ['pointerdown','keydown','scroll']) {
    window.addEventListener(type, () => record(), {passive:true})
  }
})()
