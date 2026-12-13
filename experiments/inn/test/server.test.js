import test from 'node:test'
import assert from 'node:assert/strict'
import { once } from 'node:events'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { mkdtempSync, rmSync } from 'node:fs'
import { WebSocket } from 'ws'
import { launch } from '../server/index.js'
import { World, cycle } from '../server/world.js'

async function player(server,key){
  const socket=new WebSocket(server.address.replace('http','ws')+'/play')
  const history=[],waiters=new Set()
  const send=m=>socket.send(JSON.stringify(m))
  socket.on('message',b=>{
    const v=JSON.parse(b)
    history.push(v)
    for(const fn of waiters)fn(v)
  })
  const wait=(type,check=()=>true)=>new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{waiters.delete(fn);reject(Error('Timed out waiting for '+type+' after '+JSON.stringify(history.slice(-3).map(m=>[m.type,m.actor,m.ai,m.roster?.[4].auto]))))},3500)
    const fn=v=>{if(v.type===type&&check(v)){waiters.delete(fn);clearTimeout(timer);resolve(v)}}
    waiters.add(fn)
  })
  const hello=wait('welcome')
  await hello
  const ack=wait('state');send({type:'join',key});await ack
  return {send,wait,history,socket}
}
const claim=(day,id)=>({type:'act',verb:'book',day,id})
test('100 WebSocket races with alternating first mover and lost reply recovery',async()=>{
  const server=await launch({port:0,memory:true})
  const w=server.world
  try{
    const players=await Promise.all(server.keys.slice(0,2).map(key=>player(server,key)))
    // Advance the clock by a whole day for each trial, without resetting any receipts.
    w.run("UPDATE people SET coins=1000 WHERE id<2")
    const latency=[]
    for(let d=1;d<=100;d++){
      if(d>1&&(d-1)%18===0)await new Promise(r=>setTimeout(r,1050))
      if(d!==1)w.run('UPDATE meta SET start=start-?',cycle)
      const id='race--'+d
      const responses=players.map(p=>p.wait('result',v=>v.id===id))
      const start=performance.now()
      players[d%2].send(claim(d,id))
      players[1-d%2].send(claim(d,id))
      const res=await Promise.all(responses)
      latency.push(performance.now()-start)
      assert.equal(res.filter(r=>r.ok).length,1)
      const winner=res.findIndex(r=>r.ok)
      assert.equal(w.snapshot(1).room,winner)
      const hit=players[winner].wait('result',r=>r.replayed)
      players[winner].send(claim(d,id));assert.equal((await hit).ok,true)
      assert.equal(w.person(4).coins,24+d*8)
      assert.equal(w.person(0).coins+w.person(1).coins,2000-d*8)
    }
    assert.equal(w.row('SELECT COUNT(*) AS n FROM receipts').n,100)
    latency.sort((a,b)=>a-b)
    console.log('Both booking responses over loopback, ms median / p95',latency[49].toFixed(2),latency[94].toFixed(2))
  }finally{await server.close()}
})
test('disk restart either side of commit, rollback, stale days and replay',()=>{
  const dir=mkdtempSync(join(tmpdir(),'saltmere-'))
  let w
  try{
    const path=join(dir,'test.sqlite')
    w=new World(path)
    const key=w.person(0).key
    w.db.exec('BEGIN IMMEDIATE')
    w.apply(0,'book',1)
    w.close()
    w=new World(path)
    assert.equal(w.snapshot(0).room,null)
    assert.equal(w.person(0).coins,24)
    w.act(0,claim(1,'claim-1'));w.close()
    w=new World(path)
    assert.equal(w.person(0).key,key)
    assert.equal(w.act(0,claim(1,'claim-1')).replayed,true)
    assert.equal(w.person(0).coins,16)
    assert.equal(w.snapshot(4).receipt.amount,8)
    assert.equal(w.snapshot(1).receipt,null)
    assert.equal(w.act(1,claim(1,'claim-1')).ok,false)
    assert.throws(()=>w.act(0,{id:'claim-1',day:1,verb:'deliver'}))
    w.advance(w.time().start+cycle)
    assert.equal(w.snapshot(1).room,null)
    assert.equal(w.act(1,claim(1,'stale-one')).ok,false)
    assert.equal(w.act(1,claim(2,'new-one')).ok,true)
  }finally{w.close();rmSync(dir,{recursive:true})}
})
test('information never reaches a bystander or returning owner, and stale scope cannot become public',async()=>{
  const app=await launch({port:0,memory:true})
  try{
    const [guest,other]=await Promise.all([0,2].map(n=>player(app,app.keys[n])))
    const pair=guest.wait('pair')
    guest.send({type:'invite',to:4})
    const {id}=await pair
    const reply=guest.wait('chat',m=>m.ai)
    guest.send({type:'talk',scope:id,text:'Gannet in the wind'})
    await reply
    const ended=guest.wait('end')
    const mara=await player(app,app.keys[4])
    await ended
    const denied=guest.wait('error')
    guest.send({type:'talk',scope:id,text:'Gannet after takeover'})
    await denied
    const heard=mara.wait('chat')
    guest.send({type:'talk',text:'Good evening'})
    assert.equal((await heard).text,'Good evening')
    for(const p of [mara,other])assert.doesNotMatch(JSON.stringify(p.history),/Gannet|You’ll have to/)
    const closed=once(mara.socket,'close')
    const transferred=guest.wait('state',s=>s.roster[4].auto)
    mara.socket.close();await closed;await transferred
    const times=[]
    for(let i=0;i<100;i++){
      const before=performance.now()
      const answer=guest.wait('chat',m=>m.ai)
      guest.send({type:'talk',text:'Tell me about the ship.'})
      assert.match((await answer).text,/Starling/)
      times.push(performance.now()-before)
      if(i%30===29)await new Promise(r=>setTimeout(r,1050))
    }
    times.sort((a,b)=>a-b)
    console.log('Scripted reply in ms over loopback, median / p95',times[49].toFixed(2),times[94].toFixed(2))
  }finally{await app.close()}
})
test('work is paid once, and only the first informed player can change the harbor',()=>{
  const w=new World(':memory:')
  const step=(i,verb)=>w.act(i,{verb,day:1,id:'event-'+i+verb})
  try{
    assert.equal(step(3,'hide').ok,false)
    assert.ok(step(1,'deliver').ok)
    assert.ok(!w.act(1,{id:'second-attempt',verb:'deliver',day:1}).ok)
    assert.equal(w.person(1).coins,30)
    step(1,'ledger');step(2,'ledger')
    assert.ok(step(1,'bell').ok)
    assert.ok(!step(2,'hide').ok)
    assert.equal(w.snapshot(3).ending,'bell')
  }finally{w.close()}
})
