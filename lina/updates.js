// Change the asset version in index.html when publishing a new release.
(() => {
  const notice = document.querySelector('#upgrade')
  const selector = 'script[src^="app.js"]'
  const version = doc => doc.querySelector(selector)?.getAttribute('src')
  let checking = false
  async function checkVersion(){
    if (checking || document.hidden || !notice.hidden) return
    checking = true
    try {
      const url = new URL('./', location.href)
      url.searchParams.set('check', Date.now())
      const response = await fetch(url, {cache:'no-store'})
      if (!response.ok) return
      const template = document.createElement('template')
      template.innerHTML = await response.text()
      const latest = version(template.content)
      if (latest && latest !== version(document)) {
        notice.querySelector('a').href = url.href
        notice.hidden = false
      }
    } catch {
      // A failed update check must never interrupt a workout.
    } finally {
      checking = false
    }
  }
  window.addEventListener('pageshow', checkVersion)
  document.addEventListener('visibilitychange', checkVersion)
})()
