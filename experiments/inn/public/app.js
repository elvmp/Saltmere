const $=id=>document.getElementById(id)
const on=(id,fn)=>$(id).onclick=fn
const unreal=new URLSearchParams(location.search).has('unreal')
const paths={
moon:'M20 14A9 9 0 0 1 10 3a9 9 0 1 0 10 11Z M17 3v6m-3-3h6',
coin:'M4 10V6c0-4 16-4 16 0v12c0 4-16 4-16 0v-8M4 6c0 4 16 4 16 0M4 10c0 4 16 4 16 0M4 14c0 4 16 4 16 0',
people:'M2 20v-1a6 6 0 0 1 12 0v1M12 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M16 4a4 4 0 0 1 0 7m1 3q5 1 5 6',
book:'M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15',
sound:'M3 9h4l5-5v16l-5-5H3z M16 8q4 4 0 8m3-11q7 7 0 14',
mute:'M3 9h4l5-5v16l-5-5H3z M16 9l6 6m0-6-6 6',
mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0zM5 11a7 7 0 0 0 14 0M12 18v4m-4 0h8',
send:'M3 11 21 3l-7 18-3-8-8-2Zm8 2L21 3',
key:'M12 8a5 5 0 1 1-10 0 5 5 0 0 1 10 0Zm-1 3 10 10m-3-3 3-3m-6 0 2-2',
ship:'M3 15h18l-3 4H6zM11 3 3 12h8zm3 1v8h6zm-2-2v13M2 22q3-2 5-1t5 0 5 0 5 0',
chat:'M4 4h16v13H9l-5 4zm4 5h8m-8 4h4',
me:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 8 0 0 1 16 0',
lock:'M5 10h14v11H5zm3 0V7a4 4 0 0 1 8 0v3m-4 5v2',
bell:'M4 18h16q-2-3-2-8a6 6 0 0 0-12 0q0 5-2 8M12 2v2m-2 17h4',
door:'M3 21h18M6 21V4h12v17m-4-8h1',
eye:'M2 12Q12-2 22 12 12 26 2 12Zm13 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0'}
function label(el,path,title=''){
  el.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[path]+'"/></svg>'
  if(title)el.append(document.createTextNode(title))
}
for(const [id,path] of Object.entries({journal:'book',moon:'moon',sound:'mute',mic:'mic',send:'send',audience:'people'}))label($(id),path)
const D=$('drawer'),content=$('content')
let ws,state,pair,invite,tab,voice=false,cloud=false,listening=false,rec,micStream,player,turn,toastTimer,retry,hold=false,frames=0
let token=location.hash.slice(1)||sessionStorage.saltKey||''
if(location.hash)history.replaceState(null,'',location.pathname+location.search)
const messages=[]
const pending=new Map()
const uid=()=>Array.from(crypto.getRandomValues(new Uint32Array(4)),x=>x.toString(16)).join('')
const send=m=>{if(ws?.readyState===1)ws.send(JSON.stringify(m));else note('Reconnecting to the inn…')}
function note(text){clearTimeout(toastTimer);$('toast').hidden=false;$('toast').textContent=text;toastTimer=setTimeout(()=>$('toast').hidden=true,4200)}
function line(name,badge,text){
  $('speaker').textContent=name;$('badge').textContent=badge;$('line').textContent=text
  $('line').scrollTop=0
}
function page(title){
  content.replaceChildren();D.querySelector('h2').textContent=title
  if(!D.open)D.showModal()
}
function p(body,tag='p'){const n=document.createElement(tag);n.textContent=body;content.append(n);return n}
function opt(title,run,icon){
  const b=p(title,'button')
  if(icon)label(b,icon,title)
  b.onclick=()=>{D.close();run()}
  return b
}
function act(verb){
  if(!state||pair&&verb==='book'&&state.away)return
  const m={type:'act',verb,id:uid(),day:state.day}
  pending.set(m.id,m);send(m)
}
function action(icon,title,run){
  const b=document.createElement('button');b.className='option';label(b,icon,title)
  b.onclick=()=>{interrupt();run()};$('actions').append(b)
}
function render(){
  const {coins,room,me,day,roster,clue,ending,away}=state
  label($('purse'),'coin',coins+' cr')
  label($('people'),'people',roster.filter(r=>r.online&&!r.auto).length+' / 5')
  label($('who'),'me',roster[me].name)
  label($('log'),unreal?'door':'chat',unreal?'Step back':'History')
  label($('audience'),pair?'lock':'people',pair?roster[pair.other].name:'Public')
  $('say').placeholder=away?'Take control to speak':pair?'Private message…':roster[4].auto?'Say something to Mara…':'Speak to the room…'
  $('say').disabled=away
  $('task').textContent=ending?'See how Saltmere changed':clue?'Decide the fate of the ship':'Read the ship’s ledger'
  $('actions').replaceChildren()
  if(away){action('me','Take control',()=>send({type:'control',away:false}));return}
  if(invite&&invite.until>Date.now())action('lock','Join '+roster[invite.from].name,()=>{send({type:'accept',id:invite.id});invite=null})
  else if(pair)action('people','End private talk',()=>send({type:'leave'}))
  else if(me===4)action('me','Let AI take over',()=>send({type:'control',away:true}))
  else if(room===null)action('key','Take a room · 8 cr',booking)
  else action('key',room===me?'My brass key':'Loft occupied',purse)
  action('book',clue?(ending?'Read the news':'Choose a fate'):'Read the ledger',story)
  action('ship','Ask about the ship',()=>say('Tell me about the Starling.'))
  if(unreal&&!hold)document.title='desk:'+(room===null?'Loft available':'Loft taken')
  clock()
}
function clock(){
  if(!state)return
  const mins=Math.floor(((Date.now()-state.start+state.skew)/18000000*1440+1190)%1440)
  $('time').textContent='Day '+state.day+'   ·   '+String(Math.floor(mins/60)).padStart(2,'0')+':'+String(mins%60).padStart(2,'0')
}
function intro(){
  const me=state.roster[state.me]
  if(pair)line(state.roster[pair.other].name,'Private','Only the two of you can hear this conversation.')
  else if(state.away)line('Mara Vale','AI in control','Your inn stays open while you’re away. Private exchanges stay private.')
  else if(state.me===4)line('Mara Vale','You · Innkeeper','You’re behind the bar. Talk to the guests, or let your AI take a shift.')
  else if(!state.roster[4].auto)line('Lantern House','Public','Mara is here in person. Ask her about the Starling.')
  else line('Mara Vale','Innkeeper · AI',state.visits>1?'Back again, '+me.name+'? I kept your place by the fire.':'Twelve came ashore. Thirteen signed my book.\nCare to take a look?')
}
function booking(){
  page('The harbor loft')
  p('One room above the inn. Eight crowns buys the key until the next tide. The sale appears in the public ledger.')
  p('In your purse · '+state.coins+' crowns')
  opt('Confirm · 8 crowns',()=>act('book'),'key');opt('Leave the key',()=>{})
}
function purse(){
  page('Your purse')
  p(state.coins+' crowns · Day '+state.day)
  p(state.receipt?'Loft receipt · '+state.roster[state.receipt.guest].name+' paid Mara '+state.receipt.amount+' crowns.':state.room===null?'One room remains.':'The room is taken.')
  if(state.room===null&&state.me!==4)opt('See the room offer',booking,'key')
  if(!state.paid)opt('Work on the quay',cargo,'ship')
  if(state.me===4)opt(state.away?'Return to the bar':'Hand the inn to your AI',()=>send({type:'control',away:!state.away}))
}
function story(){
  page('The Thirteenth Name')
  if(state.ending){p(state.ending==='bell'?'The watch has lit the reef. The thirteenth sailor is coming home.':'The page is gone. For now, the reef keeps its secret.');opt('Read the town news',journal,'book');return}
  if(!state.clue){p('The Starling was lost thirty years ago. Tonight she sailed into Saltmere under full canvas, without a day of wear. A wet ledger lies open beside the key.');opt('Inspect the last signature',()=>act('ledger'),'book')}
  else {
    p('Thirteen signatures. The last is yours, dated thirty years ago. A tiny bell is drawn beside it.')
    p('Your choice changes the story for everyone until the next tide.')
    opt('Ring the harbor bell',()=>{chime();act('bell')},'bell')
    opt('Hide the page in the tide',()=>act('hide'),'eye')
    opt('Decide later',()=>{})
  }
}
function cargo(){
  page('Aboard the Starling')
  p('A thin rope of seawater runs from the gangplank to the inn. The captain is paying six crowns for each hand that brings a crate ashore.')
  if(!state.paid)opt('Carry a crate · earn 6 cr',()=>act('deliver'),'ship')
  else p('You’ve already been paid for your share.')
  opt('Follow the story',story,'book')
}
function people(){
  page('In the Lantern House')
  p('Public messages reach the room. A private invitation opens a separate conversation. A change of control ends it.')
  if(pair)opt('End private talk',()=>send({type:'leave'}),'lock')
  if(invite&&invite.until>Date.now())opt('Accept invitation from '+state.roster[invite.from].name,()=>{send({type:'accept',id:invite.id});invite=null},'lock')
  state.roster.forEach((v,i)=>{
    const what=v.name+(v.auto?' · Offline AI':v.online?' · Here':' · Away')
    if(i===state.me)p(what+' · You')
    else if(v.online||v.auto)opt(what+'   /   Invite',()=>send({type:'invite',to:i}),'lock')
    else p(what)
  })
  opt('Read recent messages',historyPage,'chat')
}
function historyPage(){
  page('Conversation')
  p('Public lines from this visit. Private lines disappear when you leave the conversation.')
  const list=messages.filter(m=>m.scope===(pair?.id||null))
  if(!list.length)p('No messages yet.')
  for(const m of list.slice(-35).reverse())p(state.roster[m.actor].name+(m.ai?' · AI':'')+' — '+m.text)
}
function journal(){
  page('Harbor journal')
  opt('The Thirteenth Name',story,'book')
  opt('Work on the quay',cargo,'ship')
  opt('Conversation history',historyPage,'chat')
  p('Town news').className='over'
  for(const news of state.news.length?state.news:['The Starling has returned after thirty years at sea.'])p(news)
}
function say(text){
  if(!text.trim()||state?.away)return
  interrupt()
  send({type:'talk',text,scope:pair?.id||null,cloud})
  $('say').value=''
}
function chime(){
  try{
    const ctx=new AudioContext()
    for(const f of [293.66,588,880,1469]){
      const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=f
      g.gain.setValueAtTime(26/f,ctx.currentTime);g.gain.exponentialRampToValueAtTime(.0001,ctx.currentTime+3)
      o.connect(g);g.connect(ctx.destination);o.start();o.stop(ctx.currentTime+3)
    }
    setTimeout(()=>ctx.close(),3500)
  }catch{}
}

function silence(){
  turn=null
  window.speechSynthesis?.cancel()
  if(player){player.pause();player=null}
}
function endMic(){
  listening=false
  $('mic').classList.remove('on')
  if(rec){rec.onend=null;rec.onresult=null;rec.onerror=null;rec.state==='recording'?rec.stop():rec.abort?.();rec=null}
  micStream?.getTracks().forEach(t=>t.stop());micStream=null
}
function interrupt(){silence();endMic();if(ws?.readyState===1)send({type:'interrupt'})}
function readLocal(text){
  if(!voice||hold)return
  const synth=window.speechSynthesis
  if(!synth)return note('Speech playback unavailable here. Use the Chrome client for voice.')
  const u=new SpeechSynthesisUtterance(text)
  u.voice=synth.getVoices().find(v=>v.localService&&v.lang.startsWith('en'))||null
  if(!u.voice)return note('No installed English voice. Text remains available.')
  u.rate=1.04;synth.speak(u)
}
function sound(){
  page('Sound & voice')
  p('Use an installed English voice for Mara. You can interrupt her by typing, pressing V or clicking the microphone.')
  opt(voice?'Mute Mara':'Hear Mara',()=>{voice=!voice;silence();label($('sound'),voice?'sound':'mute');if(voice)readLocal('Welcome to Saltmere.')},voice?'mute':'sound')
  const c=state.capabilities
  if(c.claude||c.deepgram||c.azure){
    p('Optional cloud services for public speech only. Enabled services here include '+[c.claude?'Claude':null,c.deepgram?'Deepgram':null,c.azure?'Azure':null].filter(Boolean).join(', ')+'. Public input may be sent to these providers and incur charges.')
    opt(cloud?'Turn off cloud services':'Allow cloud for my public speech',()=>{cloud=!cloud;interrupt()})
  }
  p('The microphone sends a transcript as your message. Browser recognition may process audio online. Private conversations use text only. No voice cloning.')
}
async function mic(){
  if(listening){interrupt();return}
  if(!state||pair||state.away)return note('Voice input is only available in public conversation.')
  interrupt()
  if(!sessionStorage.micConsent){
    page('Use your microphone?')
    p('Speech will be transcribed and sent to the room. Recognition may send your audio to '+(cloud&&state.capabilities.deepgram?'Deepgram':'your browser’s speech service')+'.')
    opt('Continue with speech',()=>{sessionStorage.micConsent='yes';mic()});opt('Keep typing',()=>{});return
  }
  listening=true;$('mic').classList.add('on')
  if(cloud&&state.capabilities.deepgram&&window.MediaRecorder&&MediaRecorder.isTypeSupported('audio/webm;codecs=opus')){
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:true})
      if(!listening||pair){stream.getTracks().forEach(t=>t.stop());return}
      micStream=stream;rec=new MediaRecorder(stream,{mimeType:'audio/webm;codecs=opus'})
      rec.ondataavailable=async e=>{const bytes=await e.data.arrayBuffer();if(listening&&rec===e.target&&ws.readyState===1)ws.send(bytes)}
      send({type:'mic',cloud:true})
      const active=rec;setTimeout(()=>{if(rec===active)interrupt()},20000)
      return
    }catch{endMic();return note('Microphone unavailable. Type instead.')}
  }
  const ASR=window.SpeechRecognition||window.webkitSpeechRecognition
  if(!ASR){endMic();return note('Speech recognition unavailable here. Open the Chrome client or type.')}
  rec=new ASR();rec.lang='en-US';rec.interimResults=true
  rec.onresult=e=>{
    const v=e.results[0];$('say').value=v[0].transcript
    if(v.isFinal)say(v[0].transcript)
  }
  rec.onend=endMic
  rec.onerror=()=>{endMic();note('Didn’t catch that. Try the microphone again or type.')}
  try{rec.start()}catch{endMic();note('Cannot start speech recognition.')}
}
function clearPrivate(){
  interrupt()
  pair=null;invite=null;$('say').value=''
  for(let i=messages.length-1;i>=0;i--)if(messages[i].scope)messages.splice(i,1)
  if(D.open)D.close()
  if(state){render();intro()}
}
function receive(m){
  if(m.type==='welcome'){send({type:'join',key:token});return}
  if(m.type==='joined'){
    token=m.key;sessionStorage.saltKey=token
    for(const a of pending.values())send(a)
    return
  }
  if(m.type==='state'){
    const initial=!state,change=!initial&&state.roster[4].auto!==m.roster[4].auto
    state={...m,skew:m.now-Date.now()}
    render()
    if(initial||change)intro()
    if(change)note(m.roster[4].auto?'Mara’s offline AI has taken over.':'Mara is back in person.')
    return
  }
  if(m.type==='error'){
    endMic()
    if(!state){
      line('Lantern House','Private session',m.text)
      $('actions').replaceChildren()
      action('people','Reconnect',()=>{token='';sessionStorage.removeItem('saltKey');connect()})
    }
    note(m.text);return
  }
  if(m.type==='notice')return note(m.text)
  if(m.type==='invite'){
    const v=invite={...m,until:Date.now()+30000}
    note(state.roster[m.from].name+' wants to speak privately.')
    render();setTimeout(()=>{if(invite===v){invite=null;render()}},30000);return
  }
  if(m.type==='end'){clearPrivate();note(m.text);return}
  if(m.type==='pair'){clearPrivate();pair=m;intro();render();return}
  if(m.type==='interrupt'){interrupt();return}
  if(m.type==='result'){
    pending.delete(m.id)
    line(m.ok?'Harbor ledger':'Lantern House',m.ok?'Recorded':'Notice',m.text)
    return
  }
  if(m.type==='chat'){
    if(m.scope!==null&&m.scope!==pair?.id)return
    messages.push(m);if(messages.length>80)messages.shift()
    if((pair?.id||null)!==m.scope)return
    silence()
    line(m.actor===4?'Mara Vale':state.roster[m.actor].name,(m.scope?'Private':'Public')+(m.ai?' · AI':''),m.text)
    if(m.ai&&voice&&!hold){
      turn=m.turn
      if(m.voice&&cloud){const t=turn;setTimeout(()=>{if(t===turn){turn=null;readLocal(m.text)}},1800)}
      else{turn=null;readLocal(m.text)}
    }
    return
  }
  if(m.type==='audio'&&voice&&turn===m.turn&&m.audio&&!hold){
    turn=null
    player=new Audio('data:audio/mpeg;base64,'+m.audio);player.play().catch(()=>note('Audio unavailable.'))
  }
  if(m.type==='micReady'&&listening&&rec?.state==='inactive'){rec.start(150);note('Listening…')}
  if(m.type==='transcript'&&listening){$('say').value=m.text;if(m.final)say(m.text)}
}
function connect(){
  clearTimeout(retry)
  if(ws){ws.onclose=null;ws.close()}
  ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/play')
  ws.onmessage=e=>receive(JSON.parse(e.data))
  ws.onclose=e=>{
    clearPrivate();state=null
    if(e.code===4003)return
    line('Lantern House','Offline','Reconnecting to the inn…')
    retry=setTimeout(connect,1300)
  }
}
function go(fn){return ()=>{if(state)fn()}}
on('close',()=>D.close());D.onclick=e=>{if(e.target===D)D.close()}
on('people',go(people));on('audience',go(people));on('purse',go(purse));on('who',go(purse));on('journal',go(journal))
on('sound',go(sound));on('quest',go(story));on('ship',go(cargo));on('mic',mic)
on('log',go(()=>{if(!unreal)return historyPage();interrupt();hold=true;document.title='walk:'+(state.room===null?'Loft available':'Loft occupied')}))
window.saltReturn=()=>{hold=false;if(state)render()}
$('chat').onsubmit=e=>{e.preventDefault();if(state)say($('say').value)}
$('say').oninput=()=>{if(turn||player||window.speechSynthesis?.speaking)interrupt()}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){interrupt();return}
  if(D.open||e.target.tagName==='INPUT'||e.altKey||e.ctrlKey||e.repeat||!state)return
  if(e.key.toLowerCase()==='v')mic()
  if(e.key.toLowerCase()==='j')journal()
  if(e.key==='Enter'&&e.target.tagName!=='BUTTON'){e.preventDefault();$('say').focus()}
})
setInterval(clock,1000);connect()
