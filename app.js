(() => {
  'use strict'
  const el=id=>document.getElementById(id)
  const txt=(id,value)=>{el(id).textContent=value}
  const val=id=>el(id).value
  const listen=(id,ev,fn)=>el(id).addEventListener(ev,fn)
  const pad=n=>String(n).padStart(2,'0')
  const stamp=d=>d.slice(8,10)+'.'+d.slice(5,7)+'.'+d.slice(0,4)
  const fmt=x=>(x>0?'+':'')+(x/10).toFixed(1).replace('.',labels.decimal).replace('-','−')
  const degree=x=>fmt(x)+' °C'
  const gap=r=>r[2]-r[0]
  const winner=r=>1-Math.sign(gap(r))
  const names=['CIM',labels.tie,'MAG']
  const hour=h=>pad(h)+':00'
  const dates=series.map(([d,obs])=>({date:d,obs,season:String(+d.slice(0,4)-(d.slice(5,7)!=='12')),month:'m'+d.slice(5,7)}))
  const timeline=dates.flatMap(day=>day.obs.map((r,i)=>{
    const end=Date.parse(day.date+'T00:00Z')+(i+1)*3600000
    const iso=new Date(end).toISOString().slice(0,16)
    return {end,r,season:day.season,iso,stamp:stamp(iso)+' '+iso.slice(11),gap:gap(r)}
  }))
  const rows=arr=>arr.map(cells=>'<tr><th scope="row">'+cells[0]+'</th>'+cells.slice(1).map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')
  const head=cells=>'<thead><tr>'+cells.map(n=>'<th scope="col">'+n+'</th>').join('')+'</tr></thead>'
  const q=new URL(location.href).searchParams
  const set=(id,v)=>{if([...el(id).options].some(o=>o.value===v))el(id).value=v}
  const fill=(id,items)=>el(id).replaceChildren(...items.map(([s,v])=>new Option(s,v)))
  let events=[],active=[],selected=[],period=[],cell='',started=false
  const params=['thresh','winter','event','scrub','period','first','second','day']
  function sync(){
    if(!started)return
    const u=new URL(location.href)
    u.search=''
    for(const key of params)u.searchParams.set(key,val(key))
    if(cell)u.searchParams.set('cell',cell)
    for(const [id,tag] of [['linkRun','runs'],['linkClock','compare']]){
      u.hash=tag
      el(id).href=u.href
    }
    for(const a of document.querySelectorAll('#langs a')){
      const target=new URL(a.href)
      if(target.protocol==='file:'&&target.pathname.endsWith('/'))target.pathname+='index.html'
      target.search=(val('thresh')==='1'&&val('winter')==='all'&&val('event')==='0'&&val('scrub')==='58'&&val('period')==='all'&&val('first')==='8'&&val('second')==='15'&&!cell&&val('day')==='2022-01-01')?'':u.search
      target.hash=location.hash
      a.href=target.href
    }
  }
  function selectHour(){
    const i=Number(val('scrub'))-1,h=active[i]
    txt('selectedTime',h.stamp+' CET')
    ;['mag','otl','cim'].forEach((id,n)=>txt(id,degree(h.r[n])))
    txt('diff',degree(h.gap))
    el('scrub').setAttribute('aria-valuetext',h.stamp+' CET · '+degree(h.gap))
    el('earlier').disabled=i===0
    el('later').disabled=i===active.length-1
    for(const child of el('bars').children)child.classList.toggle('current',child===el('bars').children[i])
    for(const row of el('runData').children)row.classList.toggle('activeRow',row===el('runData').children[i])
    sync()
  }
  function drawRun(pointer){
    active=events[+val('event')]
    const n=active.length
    const peak=Math.max(...active.map(h=>h.gap))
    txt('count',n+' '+(n===1?labels.one:labels.cases))
    txt('extent',active[0].stamp+' – '+active[n-1].stamp+' CET')
    txt('fromDay',active[0].stamp)
    txt('toDay',n>1?active[n-1].stamp:'')
    el('bars').innerHTML=active.map(h=>'<i style="height:'+h.gap/150*100+'%" title="'+h.stamp+' · '+degree(h.gap)+'"></i>').join('')
    el('bars').setAttribute('aria-label',labels.gap+' · '+el('count').textContent+' · '+el('extent').textContent)
    el('scrub').max=n
    el('scrub').value=Number.isInteger(+pointer)&&+pointer>0&&+pointer<=n?+pointer:active.findIndex(h=>h.gap===peak)+1
    el('runData').innerHTML=rows(active.map(h=>[h.stamp,...h.r.map(fmt),fmt(h.gap)]))
    selectHour()
  }
  function runs(event,pointer){
    const threshold=Number(val('thresh')),winter=val('winter')
    events=[]
    let last=0
    for(const h of timeline){
      if((winter!=='all'&&h.season!==winter)||h.gap<threshold)continue
      if(h.end-last!==3600000)events.push([])
      events[events.length-1].push(h)
      last=h.end
    }
    events.sort((a,b)=>b.length-a.length||a[0].end-b[0].end)
    fill('event',events.map((run,i)=>[run.length+' h · '+run[0].stamp,i]))
    set('event',event)
    drawRun(pointer)
  }
  function clock(a,b){
    const counts=Array.from({length:24},(_,i)=>{
      const col=[0,0,0]
      for(const d of period)col[winner(d.obs[i])]++
      return col
    })
    const max=Math.max(1,...counts.map(c=>c[0]))
    el('clock').innerHTML=counts.map(([n],ix)=>{
      const i=ix+1,cls=a===i?'a':b===i?'b':''
      const marked=cls&&!(i===b&&Math.abs(a-b)===1&&Math.abs(n-counts[a-1][0])/max<0.2)
      return '<i class="'+cls+'" title="'+hour(i)+' · '+n+'"><em style="height:'+(n/max*97)+'%">'+(marked?'<b>'+n+'</b>':'')+'</em><span>'+pad(i)+'</span></i>'
    }).join('')
    el('clockTable').innerHTML=rows(counts.map((r,i)=>[hour(i+1),...r]))
    txt('population',period.length+' · '+labels.dates)
  }
  function dateView(){
    const n=el('day').selectedIndex,r=selected[n]
    const a=r.obs[+val('first')-1],b=r.obs[+val('second')-1]
    const values=['MAG','OTL','CIM'].map((s,i)=>[s,degree(a[i]),degree(b[i])])
    values.push(['CIM − MAG',degree(gap(a)),degree(gap(b))])
    el('reading').innerHTML=head([labels.station,hour(val('first')),hour(val('second'))])+'<tbody>'+rows(values)+'</tbody>'
    el('prev').disabled=n===0
    el('next').disabled=n===selected.length-1
    sync()
  }
  function matrix(target='',date=''){
    const a=Number(val('first')),b=Number(val('second')),p=val('period')
    period=dates.filter(d=>p==='all'||d.season===p||d.month===p)
    clock(a,b)
    const group=Array.from({length:9},()=>[])
    for(const day of period)group[winner(day.obs[a-1])*3+winner(day.obs[b-1])].push(day)
    cell=/^[0-8]$/.test(target)&&group[+target].length?target:''
    selected=cell?group[+cell]:period
    const cells=names.map((name,i)=>[name,...names.map((other,j)=>{
      const id=String(i*3+j),n=group[+id].length
      return '<button type="button" data-cell="'+id+'" aria-label="'+hour(a)+' '+name+', '+hour(b)+' '+other+' · '+n+'" aria-pressed="'+(id===cell)+'" '+(n?'':'disabled')+'>'+n+'</button>'
    })])
    el('cross').innerHTML=head([pad(a)+' → '+pad(b),...names])+'<tbody>'+rows(cells)+'</tbody>'
    el('clear').disabled=cell===''
    txt('matching',selected.length+' '+labels.per+' '+period.length)
    fill('day',selected.map(d=>[stamp(d.date),d.date]))
    set('day',date)
    dateView()
  }
  function csv(name,header,body){
    const stream=[header,...body].map(r=>r.join(',')).join('\r\n')+'\r\n'
    const url=URL.createObjectURL(new Blob([stream],{type:'text/csv;charset=utf-8'}))
    const a=document.createElement('a')
    a.download='Taza-Ticino-'+name+'.csv';a.href=url
    document.body.appendChild(a);a.click();a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),4000)
  }
  const num=x=>(x/10).toFixed(1)
  const fields=r=>[...r.map(num),num(gap(r))]
  listen('saveRun','click',()=>csv('hours',['end_cet','mag_c','otl_c','cim_c','cim_minus_mag_c','lower_bound_c','source'],
      active.map(h=>[h.iso+'+01:00',...fields(h.r),num(+val('thresh')),'Source: MeteoSwiss'])))
  listen('saveSelection','click',()=>csv('days',['date_cet',...['first','second'].flatMap(k=>['end_hour_cet','mag_c','otl_c','cim_c','cim_minus_mag_c'].map(h=>k+'_'+h)),'source'],
      selected.map(d=>[d.date,...['first','second'].flatMap(k=>[val(k),...fields(d.obs[+val(k)-1])]),'Source: MeteoSwiss'])))
  for(const id of ['thresh','winter'])listen(id,'change',()=>runs())
  listen('event','change',()=>drawRun())
  listen('scrub','input',selectHour)
  listen('bars','click',e=>{
    const box=el('bars').getBoundingClientRect()
    el('scrub').value=Math.min(active.length,1+Math.floor(active.length*(e.clientX-box.left)/box.width))
    selectHour()
  })
  for(const id of ['earlier','later'])listen(id,'click',()=>{
    el('scrub').value=+val('scrub')+(id==='earlier'?-1:1);selectHour()
  })
  listen('resetRun','click',()=>{set('thresh','1');set('winter','all');runs()})
  for(const id of ['period','first','second'])listen(id,'change',()=>matrix('',val('day')))
  listen('day','change',dateView)
  listen('cross','click',e=>{
    const btn=e.target.closest('button[data-cell]')
    if(!btn||btn.disabled)return
    const next=btn.dataset.cell
    matrix(cell===next?'':next,val('day'))
    el('cross').querySelector('[data-cell="'+next+'"]').focus({preventScroll:true})
  })
  listen('clear','click',()=>matrix('',val('day')))
  for(const id of ['prev','next'])listen(id,'click',()=>{el('day').selectedIndex+=id==='next'?1:-1;dateView()})
  listen('reset','click',()=>{set('period','all');set('first','8');set('second','15');matrix('','2022-01-01')})
  for(const id of ['thresh','winter','period','first','second'])set(id,q.get(id))
  runs(q.get('event'),q.get('scrub'))
  matrix(q.get('cell')||'',q.get('day')||'2022-01-01')
  started=true
  addEventListener('hashchange',sync)
  document.documentElement.classList.add('ready')
  sync()
})()
