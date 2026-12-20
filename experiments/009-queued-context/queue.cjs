// Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
// Jobs 0 and 1 use rqu and RQU respectively. S and T are handoffs.
const rules = ['open','enqueue','purge','account','session','grant']

function schedules() {
  const rows = []
  const prev = {r:'', q:'r', u:'q', S:'', T:'S', R:'S', Q:'R', U:'Q'}
  function visit(order, denominator) {
    if (order.length === 8) {
      rows.push({order, denominator})
      return
    }
    const enabled = Object.keys(prev).filter(e =>
      !order.includes(e) && order.includes(prev[e]))
    for (const e of enabled) visit(order+e, denominator*enabled.length)
  }
  visit('',1)
  return rows
}

// Ground truth depends only on the stage of actual use and the paired arm.
function oracle(order, resume) {
  const permitted = [[1,0],[0,1],[resume,0]]
  return ['u','U'].map(event=>{
    const prefix = order.split(event)[0]
    return prefix.includes('T') ? 2 : prefix.includes('S') ? 1 : 0
  }).map((stage,i)=>permitted[stage][i])
}

function simulate(order, resume, rule) {
  if (!rules.includes(rule)) throw Error('unknown rule')
  let user='A', epoch=0, grants=new Set([0])
  const jobs=[{owner:user,start:epoch}]
  const queue=new Map(), delivered=[0,0]
  for (const e of order) {
    if (e==='S' || e==='T') {
      epoch++
      user=e==='S' ? 'B' : 'A'
      grants.clear()
      if (e==='S') {
        jobs.push({owner:user,start:epoch})
        grants.add(1)
      } else if (resume) grants.add(0)
      if (rule==='purge') queue.clear()
      continue
    }
    const i=Number(e===e.toUpperCase()), job=jobs[i]
    switch(e.toLowerCase()) {
      case 'r':
        job.ready=true
        break
      case 'q':
        if (!job.ready) throw Error('not ready')
        if (['enqueue','purge'].includes(rule) && epoch!==job.start) break
        queue.set(i,job)
        break
      case 'u': {
        const item=queue.get(i)
        queue.delete(i)
        if (!item) break
        if (rule==='account' && user!==item.owner) break
        if (rule==='session' && epoch!==item.start) break
        if (rule==='grant' && !grants.has(i)) break
        delivered[i]=1
        break
      }
    }
  }
  return delivered
}

function replay() {
  return schedules().flatMap(({order,denominator})=>[0,1].map(resume=>{
    const y=oracle(order,resume)
    const row={order,resume,denominator,truth:y.join('')}
    for (const rule of rules) row[rule]=simulate(order,resume,rule).join('')
    return row
  }))
}

module.exports={rules,schedules,oracle,simulate,replay}
