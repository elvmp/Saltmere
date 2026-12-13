import { DatabaseSync } from 'node:sqlite'
import { randomBytes } from 'node:crypto'

export const crew = ['Rowan', 'Elin', 'Finn', 'Sable', 'Mara']
export const keeper = 4
export const fare = 8
export const token = () => randomBytes(24).toString('hex')
export const cycle = 5 * 3600000
export class World {
  constructor(file) {
    this.db = new DatabaseSync(file)
    this.db.exec(`PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; PRAGMA busy_timeout=3500;
    CREATE TABLE IF NOT EXISTS meta(id INTEGER PRIMARY KEY CHECK(id=1),start INTEGER NOT NULL,day INTEGER DEFAULT 1, ending TEXT);
    CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY, key TEXT UNIQUE, coins INTEGER DEFAULT 24 CHECK(coins>=0), visits INTEGER DEFAULT 0, clue INTEGER DEFAULT 0, paid INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS receipts(day INTEGER PRIMARY KEY, guest INTEGER REFERENCES people, amount INTEGER, at INTEGER);
    CREATE TABLE IF NOT EXISTS requests(actor INTEGER, id TEXT, verb TEXT, result TEXT, PRIMARY KEY(actor,id));
    CREATE TABLE IF NOT EXISTS news(seq INTEGER PRIMARY KEY, text TEXT, day INTEGER);`)
    this.run("INSERT OR IGNORE INTO meta(id,start) VALUES(1,?)",Date.now())
    crew.forEach((_,i)=>this.run("INSERT OR IGNORE INTO people(id,key) VALUES(?,?)",i,token()))
  }
  run(sql,...args){ return this.db.prepare(sql).run(...args) }
  row(sql,...args){ return this.db.prepare(sql).get(...args) }
  person(i){return this.row("SELECT * FROM people WHERE id=?",i)}
  time(){return this.row("SELECT * FROM meta WHERE id=1")}
  close(){ this.db.close() }
  atomic(fn){
    this.db.exec("BEGIN IMMEDIATE")
    try {const val=fn();this.db.exec("COMMIT");return val}
    catch(e){this.db.exec("ROLLBACK");throw e}
  }
  // Daylight wraps every five real hours. Old receipts remain immutable.
  advance(now=Date.now()){
    const {start,day}=this.time(),n=1+Math.floor((now-start)/cycle)
    if(n<=day)return false
    this.atomic(()=>{
      this.run("UPDATE meta SET day=?,ending=NULL",n)
      this.run("UPDATE people SET clue=0,paid=0")
      this.note("The tide turns. The loft is ready for another guest.")
    })
    return true
  }
  note(text){this.run("INSERT INTO news(text,day) VALUES(?,?)",text,this.time().day)}
  enter(i){this.run("UPDATE people SET visits=visits+1 WHERE id=?",i)}
  snapshot(i){
    const {start,day,ending}=this.time()
    const {coins,visits,clue,paid}=this.person(i)
    const bill=this.row("SELECT * FROM receipts WHERE day=?",day)
    const news=this.db.prepare("SELECT text FROM news ORDER BY seq DESC LIMIT 10").all().map(row=>row.text)
    return {start,day,ending,coins,visits,clue,paid,news,price:fare,room:bill?.guest??null,
      receipt:bill&&(i===bill.guest||i===keeper)?bill:null}
  }
  act(i,{verb,id,day}){
    if(!['book','ledger','deliver','bell','hide'].includes(verb)||typeof id!=='string'||!/^[a-zA-Z0-9_-]{6,72}$/.test(id))throw Error('Bad action')
    return this.atomic(()=>{
      const previous=this.row("SELECT * FROM requests WHERE actor=? AND id=?",i,id)
      if(previous){
        if(previous.verb!==verb)throw Error('Request already used')
        return {...JSON.parse(previous.result),replayed:true}
      }
      const result=this.apply(i,verb,day)
      this.run("INSERT INTO requests VALUES(?,?,?,?)",i,id,verb,JSON.stringify(result))
      return result
    })
  }
  apply(i,verb,day){
    const me=this.person(i),current=this.time()
    const fail=text=>({ok:false,text}),ok=text=>({ok:true,text})
    if(day!==current.day)return fail('The tide has changed. Check the ledger again.')
    if(verb==='book'){
      const sold=this.row("SELECT * FROM receipts WHERE day=?",day)
      if(i===keeper)return fail('You keep the inn. The loft is for a guest.')
      if(sold)return fail(sold.guest===i?'The brass key is already yours.':'The loft is taken. Your purse is untouched.')
      if(me.coins<fare)return fail('Eight crowns for the loft. Bring in a crate to earn six.')
      this.run("INSERT INTO receipts VALUES(?,?,?,?)",day,i,fare,Date.now())
      this.run("UPDATE people SET coins=coins-? WHERE id=?",fare,i)
      this.run("UPDATE people SET coins=coins+? WHERE id=?",fare,keeper)
      this.note(crew[i]+' took the loft for eight crowns.')
      return ok('The brass key is yours until the next tide. Eight crowns paid.')
    }
    if(verb==='deliver'){
      if(me.paid)return fail('Your crate is already on the quay.')
      this.run("UPDATE people SET coins=coins+6,paid=1 WHERE id=?",i)
      this.note(crew[i]+' carried a crate ashore. The captain paid six crowns.')
      return ok('Six crowns from the captain. A scrap of paper clings to the wet wood. It bears your name.')
    }
    if(verb==='ledger'){
      this.run("UPDATE people SET clue=1 WHERE id=?",i)
      return ok('Twelve sailors came ashore. A thirteenth name is inked in salt beneath theirs. '+crew[i]+'. Your own hand, dated thirty years ago.')
    }
    if(!me.clue)return fail('Look at the ledger before you decide.')
    if(current.ending)return fail('Someone has already decided the fate of the Starling.')
    this.run("UPDATE meta SET ending=?",verb)
    const result=verb==='bell'?'The bell rings. A thirteenth figure answers from the reef. By morning the whole quay will know.':'The page sinks beneath the tide. The Starling slips out unseen. Only a damp print remains on the bar.'
    this.note(crew[i]+(verb==='bell'?' rang the harbor bell. ':' hid the missing page. ')+result)
    return ok(result)
  }
}

export function answer(state,name,line){
  const q=line.toLowerCase()
  if(/room|loft|key|book|bed|stay|cost|price/.test(q))return state.room===null?'Eight crowns for the loft, '+name+'. Take the brass key if you want it.':state.room===crew.indexOf(name)?'It’s yours. Second door above the stairs. Mind the loose board.':'Someone beat you to it. Sit with me a while. The captain might need a hand.'
  if(/ship|starling|crew|name|ledger|bell|sea|sail|thirteen/.test(q))return state.ending==='bell'?'There’s a lantern on the reef. Someone heard us.':state.ending==='hide'?'An empty line in the book. Perhaps we’re safer that way.':state.clue?'If we ring the bell, everyone will see who answers. We could let the tide take that page instead.':'Twelve sailors walked off the Starling. Count the names in my ledger and tell me what you see.'
  if(/work|job|help|crate|money|earn/.test(q))return state.paid?'You’ve brought your share in. Take a seat by the fire.':'The captain pays six crowns for a crate brought in off the quay.'
  if(/remember|last time|again|know me/.test(q))return state.visits>1?'Of course I remember you, '+name+'. Back for another tide?':'First time I’ve seen you here, '+name+'. Though your name does look familiar.'
  if(/who are|your name|where|saltmere/.test(q))return 'Mara Vale. I keep the Lantern House here in Saltmere. And I keep its secrets.'
  return /hello|good|hi\b|hey/.test(q)?'Evening, '+name+'. A room, a little work, or news of the ship?':'You’ll have to give me a little more. Is it the ship, the loft, or the work you’re after?'
}
