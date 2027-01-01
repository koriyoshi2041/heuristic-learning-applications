/* Exact guillotine offcut solver. Dimensions are scaled to integers before comparisons.
 * Constraints: complete through cuts only, edge trim may use less than a full kerf.
 * First minimize sheets, then maximize a single rectangular leaf. Remaining ties
 * are broken locally by saw travel. Works in Node and as a classic browser script.
 */
function cutJob({stock,parts}) {
  const err=m=>{throw Error(m)}
  const gcd=(a,b)=>b?gcd(b,a%b):a
  const scaled=x=>{
    if(!Number.isFinite(x)||x<0||x>1e5||Math.abs(Math.round(x*1e5)-x*1e5)>1e-5)err("尺寸应在0到100000之间，最多五位小数")
    return Math.round(x*1e5)
  }
  const s=[stock.width,stock.height,stock.kerf,stock.edgeTrim,...parts.flatMap(p=>[p.width,p.height])].map(scaled)
  const g=s.reduce(gcd,100000),scale=100000/g
  const [sw,sh,k,e,...sizes]=s.map(v=>v/g),W=sw-2*e,H=sh-2*e
  if(!(W>0&&H>0))err("修边后需要有可用板面")
  if(!Number.isSafeInteger(W*H*24))err("尺寸精度过高，请减少小数位")
  const n=parts.length,N=parts.reduce((v,p)=>v+p.quantity,0)
  if(n===0||n>10||N>12||parts.some(p=>!Number.isInteger(p.quantity)||p.quantity<=0))err("每行数量填正整数，最多10种、共12件")
  let count=1
  const radix=parts.map(p=>{const r=count;count*=p.quantity+1;return r})
  if(count>1024)err("不同的零件组合过多，请减少种类或数量")
  const full=count-1,dp=[[]],subset=[[]],area=[0],sheets=[0],group=[0]
  for(let m=1;m<count;m++){
    let total=0,one=-1,A=0,L=[0]
    for(let i=0;i<n;i++){
      const r=radix[i],d=Math.floor(m/r)%(parts[i].quantity+1),l=L.length
      total+=d;if(d)one=i
      A+=d*sizes[2*i]*sizes[2*i+1]
      for(let j=1;j<=d;j++)for(let h=0;h<l;h++)L.push(L[h]+r*j)
    }
    L.shift();area.push(A);subset.push(L)
    const f=[]
    function add(w,h,o){
      if(w>W||h>H)return
      for(let v of f)if(v.w<=w&&v.h<=h)return
      for(let i=f.length-1;i>=0;i--)if(f[i].w>=w&&f[i].h>=h)f.splice(i,1)
      f.push({w,h,...o})
    }
    if(total===1){
      const w=sizes[2*one],h=sizes[2*one+1]
      if(!w||!h)err('每个零件都需要正的长和宽')
      add(w,h,{part:one,rotated:false})
      if(parts[one].canRotate)add(h,w,{part:one,rotated:true})
      if(!f.length)err('第'+(one+1)+'行零件放不进修边后的板面，请检查方向和尺寸')
    }else if(A<=W*H){
      for(const a of L){
        const b=m-a;if(!b||a>b)continue
        for(const x of dp[a])for(const y of dp[b]){
          add(x.w+k+y.w,Math.max(x.h,y.h),{x,y,axis:0})
          add(Math.max(x.w,y.w),x.h+k+y.h,{x,y,axis:1})
        }
      }
    }
    dp.push(f)
    let best=Infinity,part
    for(const a of L)if(dp[a].length&&sheets[m-a]+1<best){best=sheets[m-a]+1;part=a}
    sheets.push(best);group.push(part)
  }
  const dim=(a,w,h)=>a?h:w
  const free={type:'free',cost:0,num:0}
  function cut(a,d,w,h,p,q) {
    let r=dim(a,w,h)-d
    if(r===0){if(q!==free)err('分板尺寸有误');return p}
    if(r<0||(r<=k&&q!==free))err('分板空间不足')
    return {type:'cut',a,d,p,q,cost:p.cost+q.cost+dim(1-a,w,h),num:p.num+q.num+1}
  }
  const shorter=(x,y)=>!x||x.cost>y.cost||x.cost===y.cost&&x.num>y.num?y:x
  // Pretrim a tight block or pass spare width/height into its children.
  function flush(v,w,h) {
    const memo=v.memo??=new Map(),key=w+','+h
    if(memo.has(key))return memo.get(key)
    let z
    if(w>v.w)z=cut(0,v.w,w,h,flush(v,v.w,h),free)
    if(h>v.h)z=shorter(z,cut(1,v.h,w,h,flush(v,w,v.h),free))
    if(v.part!==undefined){
      if(w===v.w&&h===v.h)z={type:'part',i:v.part,rotated:v.rotated,cost:0,num:0}
    }else{
      for(const [x,y]of [[v.x,v.y],[v.y,v.x]]){
        const a=v.axis,d=dim(a,x.w,x.h)
        z=shorter(z,cut(a,d,w,h,flush(x,a?w:d,a?d:h),flush(y,a?w:w-d-k,a?h-d-k:h)))
      }
    }
    memo.set(key,z);return z
  }
  const ordinary=(m,w,h)=>dp[m].filter(v=>v.w<=w&&v.h<=h).reduce((p,v)=>shorter(p,flush(v,w,h)),null)
  const fits=(m,w,h)=>!m||dp[m].some(v=>v.w<=w&&v.h<=h)
  // Follow the path from stock to the distinguished offcut, compressing each
  // sibling to the thinnest strip that fits. No split consisting only of
  // waste can enlarge the distinguished leaf.
  const seen=new Map()
  function rescue(m,w,h) {
    if(!m)return {value:w*h,tree:free}
    let key=[m,w,h].join(',')
    if(seen.has(key))return seen.get(key)
    let value=0,tree=null
    for(const b of subset[m]){
      const rem=m-b
      for(let a=0;a<2;a++){
        let d=Infinity
        for(const v of dp[b])if(v.w<=w&&v.h<=h)d=Math.min(d,dim(a,v.w,v.h))
        const u=a?w:w-d-k,v=a?h-d-k:h
        if(u<=0||v<=0||u*v-area[rem]<value||!fits(rem,u,v))continue
        const t=rescue(rem,u,v)
        if(t.value>=value&&t.value>0){
          const z=cut(a,d,w,h,ordinary(b,a?w:d,a?d:h),t.tree)
          tree=t.value>value?z:shorter(tree,z);value=t.value
        }
      }
    }
    if(!tree)tree=ordinary(m,w,h)
    const result={tree,value}
    seen.set(key,result);return result
  }
  let chosen,max=-1,len=Infinity
  for(const a of subset[full])if(dp[a].length&&1+sheets[full-a]===sheets[full]&&W*H-area[a]>=max){
    const p=rescue(a,W,H)
    if(p.value<max)continue
    let z=[p.tree]
    for(let r=full-a;r;r-=group[r])z.push(ordinary(group[r],W,H))
    const d=z.reduce((v,t)=>v+t.cost,0)
    if(p.value>max||d<len){max=p.value;chosen=z;len=d}
  }
  const serial=Array(n).fill(0),units=a=>a.map(x=>x/scale)
  let largest=[0,0,0,0],target=-1
  const plans=chosen.map((root,index)=>{
    const plan={free:[],parts:[],cuts:[]}
    function visit(t,x,y,w,h){
      if(t.type==='free'){
        if(w*h===max&&target<0){largest=units([x,y,w,h]);target=index}
        plan.free.push(units([x,y,w,h]))
      }else if(t.type==='part'){
        let i=t.i,p=parts[i]
        plan.parts.push({id:(p.id||'item-'+(i+1))+'-'+(++serial[i]),index:i,label:p.label,
          x:x/scale,y:y/scale,width:w/scale,height:h/scale,rotated:t.rotated})
      }else{
        const {a,d}=t,r=dim(a,w,h)-d
        plan.cuts.push({axis:a?'Y':'X',rect:units([x,y,w,h]),at:(dim(a,x,y)+d)/scale,length:dim(1-a,w,h)/scale,kerf_used:Math.min(r,k)/scale})
        visit(t.p,x,y,a?w:d,a?d:h)
        if(r>k)visit(t.q,a?x:x+d+k,a?y+d+k:y,a?w:r-k,a?r-k:h)
      }
    }
    visit(root,e,e,W,H)
    return plan
  })
  if(serial.some((s,i)=>s!==parts[i].quantity)||max>0&&target===-1)err('回放校验失败')
  return {plans,largest,target,area:max/(scale*scale),travel:len/scale,cuts:chosen.reduce((s,t)=>s+t.num,0),states:seen.size}
}
if(typeof module!=='undefined')module.exports=cutJob
