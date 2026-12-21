// Post-plan composition check. Regenerate from Study 009 event labels.
const {scenarios,decide,judge}=require('./core.cjs')
const fs=require('node:fs')
const xs=scenarios(fs.readFileSync('../009-queued-context/outcomes.csv','utf8'))
const lines=['panel,phase,uses,late,weightedMass,weightedLate']
for(const window of [0,1,2,3]){
  for(const phase of ['A','B','return','all']){
    const rows=xs.filter(x=>x.valid && x.at+window<x.until &&
      (phase==='all'||phase===(x.at<x.s?'A':x.at<x.t?'B':'return')))
    const late=rows.filter(x=>judge(x,decide(x,2,3,1,'wait'),1)==='late')
    const mass=g=>g.reduce((n,x)=>n+1/(4*x.denominator),0)
    lines.push([window,phase,rows.length,late.length,mass(rows),mass(late)].join(','))
  }
}
fs.writeFileSync('composition.csv',lines.join('\n')+'\n')
