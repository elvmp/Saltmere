import WebSocket from 'ws'

// Optional backends are available only when explicitly enabled by the host.
const env=process.env
const enabled=env.SALTMERE_CLOUD==='1'
export const capabilities={
  claude:!!(enabled&&env.ANTHROPIC_API_KEY&&env.ANTHROPIC_MODEL),
  deepgram:!!(enabled&&env.DEEPGRAM_API_KEY),
  azure:!!(enabled&&env.AZURE_SPEECH_KEY&&/^[a-z0-9-]+$/.test(env.AZURE_SPEECH_REGION||''))
}
export async function improvise(line,signal){
  if(!capabilities.claude)return null
  const r=await fetch('https://api.anthropic.com/v1/messages',{
    method:'POST',signal:AbortSignal.any([signal,AbortSignal.timeout(2200)]),
    headers:{'x-api-key':env.ANTHROPIC_API_KEY,'anthropic-version':'2023-06-01','content-type':'application/json'},
    body:JSON.stringify({model:env.ANTHROPIC_MODEL,max_tokens:85,system:'You play Mara, warm and observant keeper of the Lantern House in Saltmere. A ship called Starling brought 12 sailors and 13 names. Reply as her in plain speech in one short sentence. No commands, transaction claims or invented facts about players. Only talk about life in this harbor.',messages:[{role:'user',content:line}]})
  })
  if(!r.ok)return null
  const content=(await r.json()).content?.[0]?.text?.trim()
  return content&&!/reserv|paid|sold|book|coin|crown|key|confirm|room|loft/i.test(content)?content.slice(0,320):null
}
export function transcribe(emit){
  if(!capabilities.deepgram)return null
  const ws=new WebSocket('wss://api.deepgram.com/v1/listen?model=nova-3&language=en&interim_results=true&smart_format=true&endpointing=350',{headers:{authorization:'Token '+env.DEEPGRAM_API_KEY}})
  let done=false,confirmed=''
  const stop=()=>{done=true;clearTimeout(limit);ws.close()}
  const fail=()=>{if(!done)emit({type:'error',text:'Speech service unavailable. Please type instead.'});stop()}
  const limit=setTimeout(fail,21000)
  ws.on('error',fail)
  ws.on('open',()=>emit({type:'micReady'}))
  ws.on('message',buffer=>{
    if(done)return
    let m
    try{m=JSON.parse(buffer.toString())}catch{return}
    if(m.type!=='Results')return
    const text=m.channel?.alternatives?.[0]?.transcript||''
    const result=(confirmed+' '+text).trim()
    if(m.is_final)confirmed=result
    if(result)emit({type:'transcript',text:result.slice(0,320),final:m.speech_final===true})
    if(m.speech_final&&result)stop()
  })
  return {write:buf=>{if(ws.readyState===1&&!done)ws.send(buf)},stop}
}
export async function speak(text,signal){
  const azure=capabilities.azure
  if(!azure&&!capabilities.deepgram)return null
  const url=azure?'https://'+env.AZURE_SPEECH_REGION+'.tts.speech.microsoft.com/cognitiveservices/v1':'https://api.deepgram.com/v1/speak?model=aura-2-thalia-en&encoding=mp3'
  const headers=azure?{'Ocp-Apim-Subscription-Key':env.AZURE_SPEECH_KEY,'Content-Type':'application/ssml+xml','X-Microsoft-OutputFormat':'audio-24khz-48kbitrate-mono-mp3','User-Agent':'Saltmere'}:{Authorization:'Token '+env.DEEPGRAM_API_KEY,'Content-Type':'application/json'}
  const body=azure?'<speak version="1.0" xml:lang="en-GB"><voice name="en-GB-SoniaNeural">'+text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')+'</voice></speak>':JSON.stringify({text})
  const r=await fetch(url,{method:'POST',headers,body,signal:AbortSignal.any([signal,AbortSignal.timeout(3000)])})
  return r.ok?Buffer.from(await r.arrayBuffer()).toString('base64'):null
}
