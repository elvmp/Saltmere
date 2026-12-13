import {launch} from '../server/index.js'
import {spawn} from 'node:child_process'
import {resolve,join} from 'node:path'
import {homedir} from 'node:os'
import {createWriteStream,existsSync,mkdirSync,readFileSync} from 'node:fs'
import {once} from 'node:events'
import assert from 'node:assert/strict'
const engine=process.env.UE_ROOT||join(homedir(),'Epic Games','UE_5.9')
const packaged=process.argv[2]
const exe=packaged?resolve(packaged):join(engine,'Engine','Binaries','Win64','UnrealEditor-Cmd.exe')
assert.ok(existsSync(exe),exe)
const app=await launch({port:0,memory:true})
mkdirSync('build',{recursive:true})
const out=resolve(packaged?'build/package-smoke.log':'build/native.log')
const log=createWriteStream(out)
try {
 const args=[...(packaged?[]:[resolve('Saltmere.uproject'),'-game']),'-RenderOffscreen','-unattended','-nop4','-nosound','-nosplash','-windowed','-ResX=1280','-ResY=800','-HarborSmoke','-HarborUrl='+app.address+'/','-stdout','-FullStdOutLogOutput','-ExecCmds=t.MaxFPS 35']
 const child=spawn(exe,args,{windowsHide:true,stdio:['ignore','pipe','pipe']})
 child.stdout.pipe(log,{end:false});child.stderr.pipe(log,{end:false})
 const [status]=await once(child,'close')
 log.end();await once(log,'finish')
 const text=readFileSync(out,'utf8')
 console.log(text.split('\n').filter(l=>l.includes('SALTMERE:')||l.includes('Error:')).slice(-10).join('\n'))
 assert.equal(status,0)
 assert.equal(app.world.person(0).visits,1,'Unreal did not sign into the test server')
 assert.ok(text.includes('SALTMERE: walk and return passed'))
 console.log('PASS Unreal connected through the embedded client, entered the native room and returned to the counter')
}finally{await app.close()}
