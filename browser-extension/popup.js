function normalize(s){return (s||'').toLowerCase().replace(/[^a-z0-9]+/g,' ')}
function pickValue(field, data){
  const key = normalize([field.name, field.id, field.placeholder, field.getAttribute('aria-label'), field.labels && Array.from(field.labels).map(l=>l.innerText).join(' ')].filter(Boolean).join(' '))
  const rules = [
    [/full name|your name|name/, 'name'], [/email|e mail/, 'email'], [/phone|mobile|telephone/, 'phone'],
    [/location|city|country/, 'location'], [/linkedin/, 'linkedin'], [/github/, 'github'], [/portfolio|website|personal site/, 'portfolio'],
    [/cover|why.*you|additional information|message/, 'cover_letter']
  ]
  for(const [rx,k] of rules){ if(rx.test(key) && data[k]) return data[k] }
  return null
}
async function fill(data){
  const fields = Array.from(document.querySelectorAll('input:not([type=hidden]):not([type=file]), textarea'))
  let count=0
  for(const f of fields){ const v=pickValue(f,data); if(v && !f.value){ f.value=v; f.dispatchEvent(new Event('input',{bubbles:true})); f.dispatchEvent(new Event('change',{bubbles:true})); count++ } }
  return count
}
document.getElementById('fill').onclick = async () => {
  const status=document.getElementById('status')
  let data
  try{ data=JSON.parse(document.getElementById('json').value) }catch(e){ status.textContent='Invalid JSON'; return }
  const [tab]=await chrome.tabs.query({active:true,currentWindow:true})
  const [{result}] = await chrome.scripting.executeScript({target:{tabId:tab.id}, func:fill, args:[data]})
  status.textContent=`Filled ${result} fields. Review manually before submit.`
}
