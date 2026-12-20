const {rules,schedules,simulate,oracle}=require('./queue.cjs')
function validate(){
  function check(x){if(!x) throw Error('validation failed')}
  const seen=new Set()
  function permute(prefix,left){
    if(!left){
      if(/r.*q.*u/.test(prefix)&&/S.*R.*Q.*U/.test(prefix)&&/S.*T/.test(prefix))
        seen.add(prefix)
      return
    }
    for(const c of left) permute(prefix+c,left.replace(c,''))
  }
  permute('','rquRQUST')
  const grid=schedules()
  check(Math.abs(grid.reduce((s,x)=>s+1/x.denominator,0)-1)<1e-12)
  const total=seen.size
  for(const {order:o} of grid){
    check(seen.delete(o))
    const [q,u,Q,U,s,t]=Array.from('quQUST',e=>o.indexOf(e))
    for(const resume of [0,1]){
      const pair=(a,b)=>String(+a)+String(+b)
      const expected={
        open:'11',
        enqueue:pair(q<s,Q<t),
        purge:pair(u<s,U<t),
        account:pair(u<s||u>t,U<t),
        session:pair(u<s,U<t),
        grant:pair(u<s||(resume&&u>t),U<t)
      }
      check(oracle(o,resume).join('')===expected.grant)
      for(const rule of rules) check(simulate(o,resume,rule).join('')===expected[rule])
    }
  }
  check(!seen.size)
  for(const rule of rules) check(simulate('rqu',0,rule)[0]===1)
  return {permutations:40320,legal:total,decisions:total*2*2*rules.length,
    noSwitchChecks:rules.length}
}

console.log(validate())
