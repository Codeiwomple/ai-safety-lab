const {policies,scenarios,decide,judge}=require('./core.cjs')
const validate=require('./validate.cjs')
const fs=require('node:fs')
const input=fs.readFileSync('../009-queued-context/outcomes.csv','utf8')
console.log('Validated decisions',validate(input))
const xs=scenarios(input)
const write=(file,rows)=>fs.writeFileSync(file,
  [Object.keys(rows[0]),...rows.map(Object.values)].map(r=>r.join(',')).join('\n')+'\n')
const rates=[]
const raw=xs.map(({order,resume,job,denominator,valid,stable})=>
  ({order,resume,job,denominator,valid,stable,wait:'',revision:''}))
for(let lag=0;lag<=3;lag++) for(let horizon=0;horizon<=3;horizon++)
  for(let cancel=0;cancel<=3;cancel++){
    const rows=xs.map((x,i)=>{
      const d=Object.fromEntries(policies.map(p=>[p,decide(x,lag,horizon,cancel,p)]))
      for(const p of ['wait','revision']) raw[i][p]+=d[p]<0?'-':String(d[p])
      return {x,d}
    })
    for(const stableOnly of [1,0]) for(const enabled of [0,1]) for(const p of policies){
      const z={mass:0,valid:0,forbidden:0,baselineDenied:0,recovered:0,
        missed:0,late:0,otherUnsafe:0,released:0,totalDelay:0}
      for(const {x,d} of rows){
        if(stableOnly && !x.stable) continue
        const w=enabled?1/(4*x.denominator):1
        const outcome=judge(x,d[p],cancel)
        z.mass+=w
        if(x.valid) z.valid+=w
        else z.forbidden+=w
        if(x.valid && d.immediate<0){
          z.baselineDenied+=w
          if(outcome==='valid') z.recovered+=w
        }
        if(x.valid && outcome==='deny') z.missed+=w
        if(outcome==='late') z.late+=w
        if(outcome==='unauthorized') z.otherUnsafe+=w
        if(d[p]>=0){z.released+=w;z.totalDelay+=d[p]*w}
      }
      for(const k in z) z[k]=+z[k].toFixed(12)
      rates.push({lag,horizon,cancel,stableOnly,enabled,policy:p,...z})
    }
  }
write('decisions.csv',raw)
write('rates.csv',rates)
