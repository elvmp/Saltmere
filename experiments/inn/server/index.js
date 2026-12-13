import { createServer } from 'node:http'
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { WebSocketServer } from 'ws'
import { World, token, crew, keeper, answer } from './world.js'
import { capabilities, improvise, speak, transcribe } from './voice.js'

const root=dirname(dirname(fileURLToPath(import.meta.url)))
const types={html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css',png:'image/png',woff2:'font/woff2'}
const files=new Map(['/','/app.js','/style.css','/inn.png'].map(f=>[f,'public'+(f==='/'?'/index.html':f)]))
for(const [id,f,w] of [['serif','cormorant-garamond',600],['sans','manrope',500],['bold','manrope',700]]){
  files.set('/'+id+'.woff2','node_modules/@fontsource/'+f+'/files/'+f+'-latin-'+w+'-normal.woff2')
}

export async function launch({port=4188,host='127.0.0.1',folder=resolve(root,'.saltmere'),memory=false}={}){
  if(!memory)mkdirSync(folder,{recursive:true})
  const world=new World(memory?':memory:':resolve(folder,'harbor.sqlite'))
  world.advance()
  const keys=crew.map((_,i)=>world.person(i).key)
  const people=new Map(), invites=new Map(), pairs=new Map()
  const send=(s,m)=>{if(s?.readyState===1)s.send(JSON.stringify(m))}
  const fail=(s,text)=>send(s,{type:'error',text})
  const all=m=>people.forEach(s=>send(s,m))
  const keeperHere=()=>people.has(keeper)&&!people.get(keeper).away
  const http=createServer((req,res)=>{
    const path=req.url.split('?')[0]
    const headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; connect-src 'self' ws: wss:; media-src 'self' blob: data:; frame-ancestors 'none'; base-uri 'none'"}
    if(path==='/health'){res.writeHead(200,{...headers,'Content-Type':'application/json'});return res.end(JSON.stringify({name:'Saltmere',online:people.size}))}
    const file=files.get(path)
    if(!file||req.method!=='GET'){res.writeHead(404);return res.end()}
    try{const data=readFileSync(resolve(root,file));res.writeHead(200,{...headers,'Content-Type':types[file.split('.').at(-1)]});res.end(data)}
    catch{res.writeHead(404);res.end()}
  })
  const wss=new WebSocketServer({noServer:true,maxPayload:65536,perMessageDeflate:false})
  http.on('upgrade',(req,socket,head)=>{
    const origin=req.headers.origin
    if(req.url!=='/play'||(origin&&origin!=='http://'+req.headers.host&&origin!=='https://'+req.headers.host))return socket.destroy()
    wss.handleUpgrade(req,socket,head,s=>wss.emit('connection',s,req))
  })
  function state(){
    const roster=crew.map((name,i)=>({name,online:people.has(i),auto:i===keeper&&!keeperHere()}))
    people.forEach((s,i)=>send(s,{type:'state',...world.snapshot(i),me:i,roster,capabilities,now:Date.now(),away:!!s.away}))
  }
  function stop(s){
    if(!s)return
    s.abort?.abort()
    s.abort=null
    s.mic?.stop()
    s.mic=null
  }
  function endPair(id){
    const p=pairs.get(id)
    if(p){pairs.delete(id);for(const n of p.members){
      const s=people.get(n)
      if(s?.pair===id){stop(s);s.pair=null;send(s,{type:'end',text:'Private conversation closed. A new invitation is needed to continue.'})}
    }}
  }
  function invalidate(i){
    for(const [id,p] of pairs)if(p.members.includes(i))endPair(id)
    for(const [id,p] of invites)if(p.members.includes(i))invites.delete(id)
    if(i===keeper)people.forEach(s=>{stop(s);send(s,{type:'interrupt'})})
  }
  function privateStart(id,members){
    const p={members,id}
    for(const n of members)endPair(people.get(n)?.pair)
    pairs.set(id,p)
    for(const n of members){
      const s=people.get(n)
      if(s&&!s.away){stop(s);s.pair=id;send(s,{type:'pair',id,other:members.find(v=>n!==v)})}
    }
  }
  function deliver(scope,m){
    if(!scope)return all(m)
    const p=pairs.get(scope)
    if(p)for(const i of p.members){const s=people.get(i);if(s?.pair===scope)send(s,m)}
  }
  async function talk(s,m){
    const i=s.actor,scope=m.scope||null,pair=pairs.get(scope)
    if((s.pair||null)!==scope||(scope&&!pair?.members.includes(i)))return fail(s,'Conversation changed. Check who is listening.')
    const line=String(m.text||'').trim().slice(0,320)
    if(!line)return
    stop(s)
    deliver(scope,{type:'chat',actor:i,text:line,scope})
    if(i===keeper||keeperHere()||(scope&&!pair.members.includes(keeper))||m.toRoom)return
    const control=new AbortController()
    s.abort=control
    const valid=()=>!control.signal.aborted&&!keeperHere()&&people.get(i)===s&&(!scope||pairs.get(scope)===pair)
    const snap=world.snapshot(i)
    let reply=answer(snap,crew[i],line)
    if(capabilities.claude&&m.cloud&&!scope&&reply.startsWith('You’ll')){
      reply=(await improvise(line,control.signal).catch(()=>null))||reply
    }
    if(!valid())return
    const voice=m.cloud&&!scope&&(capabilities.azure||capabilities.deepgram)
    const turn=token()
    deliver(scope,{type:'chat',actor:keeper,text:reply,ai:true,scope,turn,voice:!!voice})
    if(voice){
      const audio=await speak(reply,control.signal).catch(()=>null)
      if(valid())deliver(scope,{type:'audio',turn,audio})
    }
  }
  function dispatch(s,m){
    const i=s.actor
    if(m.type==='interrupt'){stop(s);return}
    if(m.type==='control'&&i===keeper){
      invalidate(i);s.away=!!m.away;state();return
    }
    if(s.away)return fail(s,'Take control of Mara first.')
    if(m.type==='leave'){endPair(s.pair);return}
    if(m.type==='invite'){
      const to=m.to
      if(!Number.isInteger(to)||i===to||(!people.has(to)&&to!==keeper))return fail(s,'That person has left.')
      const id=token(),members=[i,to]
      if(to===keeper&&!keeperHere())return privateStart(id,members)
      invites.set(id,{members,until:Date.now()+30000})
      send(people.get(to),{type:'invite',id,from:i})
      send(s,{type:'notice',text:'Invitation sent to '+crew[to]+'. Wait for them to accept.'})
      return
    }
    if(m.type==='accept'){
      const inv=invites.get(m.id)
      if(!inv||inv.members[1]!==i||Date.now()>inv.until)return fail(s,'That invitation has expired.')
      invites.delete(m.id);privateStart(m.id,inv.members);return
    }
    if(m.type==='mic'&&m.cloud&&!s.pair){
      stop(s)
      s.mic=transcribe(event=>send(s,event))
      if(!s.mic)fail(s,'Speech service unavailable.')
      return
    }
    if(m.type==='talk'){talk(s,m).catch(()=>fail(s,'Try speaking again.'));return}
    if(m.type==='act'){
      world.advance()
      const result=world.act(i,m)
      send(s,{type:'result',verb:m.verb,id:m.id,...result})
      state();return
    }
    fail(s,'Unsupported action.')
  }
  wss.on('connection',(s,req)=>{
    const loopback=['127.0.0.1','::1','::ffff:127.0.0.1'].includes(req.socket.remoteAddress)
    const local=loopback&&/^(localhost|127\.0\.0\.1|\[::1\]):\d+$/.test(req.headers.host)
    s.live=true
    const timer=setTimeout(()=>s.close(4003,'Sign in'),20000)
    const packet=()=>({type:'welcome',crew,local,busy:[...people.keys()]})
    send(s,packet())
    s.on('pong',()=>s.live=true)
    s.on('error',()=>s.terminate())
    let start=0,count=0
    s.on('message',(buf,binary)=>{
      try{
        if(Date.now()-start>1000){count=0;start=Date.now()}
        if(++count>40)return s.close(4008,'Please slow down')
        if(binary){s.mic?.write(buf);return}
        const m=JSON.parse(buf.toString())
        if(s.actor===undefined){
          if(m.type!=='join')return fail(s,'Choose a character.')
          const i=keys.indexOf(m.key)
          const seat=i!==-1?i:local&&!m.key?crew.findIndex((_,n)=>!people.has(n)):-1
          if(seat<0||people.has(seat))return fail(s,'Seat unavailable. Use an unused invitation.')
          clearTimeout(timer)
          invalidate(seat);s.actor=seat;people.set(seat,s);world.enter(seat)
          send(s,{type:'joined',key:keys[seat],actor:seat})
          state()
          return
        }
        dispatch(s,m)
      }catch{fail(s,'Could not complete the request. Check the ledger.')}
    })
    s.on('close',()=>{
      clearTimeout(timer);stop(s)
      if(s.actor!==undefined&&people.get(s.actor)===s){
        invalidate(s.actor);people.delete(s.actor);state()
      }
    })
  })
  const tick=setInterval(()=>{
    if(world.advance())state()
    for(const [id,p] of invites)if(Date.now()>p.until)invites.delete(id)
    wss.clients.forEach(s=>{if(!s.live)return s.terminate();s.live=false;s.ping()})
  },12000)
  tick.unref()
  await new Promise((ok,no)=>{http.once('error',no);http.listen(port,host,ok)})
  const address='http://127.0.0.1:'+http.address().port
  if(!memory)writeFileSync(resolve(folder,'invitations.txt'),crew.map((name,i)=>name+'   '+address+'/#'+keys[i]).join('\n')+'\n')
  return {address,world,keys,async close(){
    clearInterval(tick)
    wss.clients.forEach(s=>s.terminate())
    await new Promise(ok=>wss.close(ok))
    await new Promise(ok=>http.close(ok))
    world.close()
  }}
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const app=await launch({port:Number(process.env.PORT||4188),host:process.env.HOST||'127.0.0.1'})
  console.log('The Lantern House is open at '+app.address)
  for(const signal of ['SIGINT','SIGTERM'])process.once(signal,()=>app.close())
}
