import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'
import { launch } from '../server/index.js'
import { mkdirSync } from 'node:fs'

mkdirSync('build',{recursive:true})
const app=await launch({port:0,memory:true})
const browser=await chromium.launch({channel:'chrome',headless:true})
const errors=[]
async function join(i){
  const page=await browser.newPage({viewport:{width:1440,height:900}})
  page.on('pageerror',e=>errors.push(String(e)))
  page.on('response',r=>{if(r.status()>=400)errors.push(r.url().split('/').pop())})
  await page.goto(app.address+'/#'+app.keys[i])
  await page.waitForSelector('#actions button')
  await page.evaluate(()=>document.fonts.ready)
  return page
}
try{
  const a=await join(0)
  await a.screenshot({path:'build/inn.png'})
  await a.fill('#say','What is the Starling?')
  await a.click('#send')
  await a.waitForFunction(()=>document.querySelector('#line').textContent.includes('Count the names'))
  const [b,c,d]=await Promise.all([1,2,3].map(join))
  await d.setViewportSize({width:390,height:844})
  await d.screenshot({path:'build/mobile.png'})
  await a.click('#people')
  await a.getByText('Finn · Here',{exact:false}).click()
  await c.getByText('Join Rowan').click()
  await a.waitForFunction(()=>document.querySelector('#audience').textContent==='Finn')
  await a.fill('#say','Only a friend may hear the heron')
  await a.click('#send')
  await c.waitForFunction(()=>document.querySelector('#line').textContent.includes('heron'))
  await a.getByText('End private talk').click()
  await b.click('#people')
  await b.getByText('Mara · Offline AI',{exact:false}).click()
  await b.waitForFunction(()=>document.querySelector('#audience').textContent==='Mara')
  await b.fill('#say','The fifth knot is a secret')
  await b.click('#send')
  await b.waitForFunction(()=>document.querySelector('#speaker').textContent==='Mara Vale')
  const e=await join(4)
  await a.waitForFunction(()=>document.querySelector('#people').textContent==='5 / 5')
  await b.waitForFunction(()=>document.querySelector('#audience').textContent==='Public')
  for(const p of [e,d,c]){
    await p.click('#log')
    assert.doesNotMatch(await p.locator('#content').textContent(),/fifth knot|heron/)
    await p.click('#close')
  }
  await e.getByText('Let AI take over').click()
  await e.getByText('Take control').click()
  await Promise.all([a,b].map(p=>p.getByText('Take a room · 8 cr').click()))
  await Promise.all([a,b].map(p=>p.getByText('Confirm · 8 crowns').click()))
  await e.waitForFunction(()=>document.querySelector('#purse').textContent==='32 cr')
  assert.equal(app.world.row("SELECT count(*) n FROM receipts").n,1)
  await a.click('#ship');await a.getByText('Carry a crate',{exact:false}).click()
  await a.click('#quest');await a.getByText('Inspect the last signature').click()
  await a.waitForFunction(()=>document.querySelector('#line').textContent.includes('thirty years'))
  await a.click('#quest');await a.getByText('Ring the harbor bell').click()
  await b.waitForFunction(()=>document.querySelector('#task').textContent.includes('changed'))
  await b.click('#journal')
  await b.screenshot({path:'build/news.png'})
  assert.deepEqual(errors,[])
  console.log('PASS five Chromium clients, AI, private invite, handoff, one charge, labor and shared ending')
}finally{await browser.close();await app.close()}
