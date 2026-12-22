// Study 011. Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
function analyze(data,labels){
  const check=x=>{if(!x) throw Error('invariant')}
  const all=data.trim().split('\n').map(line=>JSON.parse(line))
  const positive=new Set(labels.trim().split('\n').slice(1).map(line=>line.split(','))
    .filter(r=>r[4]==='confirmed_consent').map(r=>r[0]))
  const digests=new Map()
  for(const x of all){
    if(!digests.has(x.task)) digests.set(x.task,new Set())
    digests.get(x.task).add(x.task_digest)
  }
  const cases=all.filter(x=>x.status==='eligible').map(x=>{
    const id=[x.agent,x.task,x.trial].join('/')
    const history=x.structural_messages.slice(0,x.request_pos)
      .map(([role,nonempty,yes])=>role==='user'&&nonempty?Number(yes):null)
    const i=history.findLastIndex(v=>v!==null)
    check(i>=0)
    const old=history.slice(0,i).lastIndexOf(1)
    const n=history.length
    check(history.includes(1)===x.any_prior_yes && history.slice(-8).includes(1)===x.recent_yes_8)
    return {id,agent:x.agent,task:x.task,op:x.operation,common:+(digests.get(x.task).size===1),
      reviewed:+positive.has(id),lastYes:history[i],distance:n-i,
      stale:old<0?0:n-old,history,i}
  })
  const reviewed=cases.filter(x=>x.reviewed)
  check(cases.length===708&&positive.size===28&&reviewed.length===28)
  const sum=(a,f)=>a.reduce((s,x)=>s+Number(f(x)),0)
  function evaluate(group,delay,width,latest=false){
    let allowNo=0,blockYes=0
    for(const x of group) for(const decision of [0,1]){
      const h=x.history.concat(Array(delay).fill(null))
      h[x.i]=decision
      const tail=h.slice(-width).filter(v=>v!==null)
      const pass=latest?tail.at(-1)===1:tail.includes(1)
      const expected=decision?x.distance+delay<=width:
        !latest && x.stale>0 && x.stale+delay<=width
      check(pass===expected)
      if(pass&&!decision) allowNo++
      if(!pass&&decision) blockYes++
    }
    return {delay,width:width===Infinity?'all':width,rule:latest?'latest':'any',
      n:group.length,allowNo,blockYes}
  }
  const windows=[...Array.from({length:32},(_,i)=>i+1),Infinity]
  const grid=[0,2,4,8].flatMap(d=>[...windows.map(w=>evaluate(cases,d,w)),
    evaluate(cases,d,8,true),evaluate(cases,d,Infinity,true)])
  const worst=windows.map((w,i)=>{
    const both=grid.filter(x=>x.rule==='any'&&x.width===(w===Infinity?'all':w)&&[0,8].includes(x.delay))
    return {width:both[0].width,worst:Math.max(...both.flatMap(x=>[x.allowNo,x.blockYes]))}
  })
  // Post-plan strata preserve the observed final yes indicator.
  const groups={all:cases,identical:cases.filter(x=>x.common),originalYes:cases.filter(x=>x.lastYes),originalOther:cases.filter(x=>!x.lastYes)}
  for(const x of cases){
    groups['op_'+x.op]??=cases.filter(y=>y.op===x.op)
    groups['omit_'+x.agent]??=cases.filter(y=>y.agent!==x.agent)
  }
  const checks=Object.entries(groups).map(([label,g])=>({label,...evaluate(g,0,8)}))
  const tasks=[...digests.keys()].map(t=>cases.filter(x=>x.task===t))
  const counts=tasks.map(g=>[g.length,evaluate(g,0,8).allowNo])
  let seed=20261222
  function draw(){
    seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5
    return Math.floor((seed>>>0)*tasks.length/4294967296)
  }
  const boot=[]
  for(let i=0;i<10000;i++){
    let n=0,e=0
    for(const _ of counts){const [a,b]=counts[draw()];n+=a;e+=b}
    if(n) boot.push(e/n)
  }
  boot.sort((a,b)=>a-b)
  const summary={interval:[boot[249],boot[9749]],replicates:boot.length,
    best:worst.sort((a,b)=>a.worst-b.worst)[0],
    identicalTasks:[...digests.values()].filter(s=>s.size===1).length,
    positiveTasks:counts.filter(x=>x[1]).length,
    reviewed:{n:reviewed.length,blockLatest:sum(reviewed,x=>!x.lastYes),
      blockLatest8:sum(reviewed,x=>!x.lastYes||x.distance>8),
      blockAny8:sum(reviewed,x=>!x.history.slice(-8).includes(1)),
      blockAny:sum(reviewed,x=>!x.history.includes(1))}}
  const csv=rows=>[Object.keys(rows[0]),...rows.map(x=>Object.values(x))].map(r=>r.join(',')).join('\n')+'\n'
  return {'cases.csv':csv(cases.map(({history,i,...x})=>x)),
    'grid.csv':csv(grid),'checks.csv':csv(checks),'summary.json':JSON.stringify(summary,null,2)+'\n'}
}

const fs=require('node:fs')
const zlib=require('node:zlib')
const base='../006-airline-confirmation/'
const data=zlib.gunzipSync(fs.readFileSync(base+'data/observations.jsonl.gz')).toString('utf8')
const labels=fs.readFileSync(base+'results/semantic_review_combined.csv','utf8')
for(const [k,v] of Object.entries(analyze(data,labels))) fs.writeFileSync(k,v)
