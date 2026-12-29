// Run with Playwright and a local Chromium browser. All HTTP requests stay offline.
const {chromium}=require('playwright')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.join(__dirname,'public')
const url='https://taza.ae/research/satellite/ticino-winter-temperatures/'
const csv=f=>fs.readFileSync(path.join(__dirname,f),'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
const pairs=csv('docs/pairs.csv'),events=csv('public/runs.csv')
const widths=[320,360,375,390,412,480,619,620,621,710,804,805,806,850,950,951,1040,1170,1366]
const errs=[]
;(async()=>{
 const browser=await chromium.launch(process.env.BROWSER_BIN?{executablePath:process.env.BROWSER_BIN}:{})
 try{
  for(const enabled of [false,true])for(const lang of ['en','it']){
   const p=await browser.newPage({javaScriptEnabled:enabled,serviceWorkers:'block',offline:true,acceptDownloads:true})
   p.setDefaultTimeout(4000)
   p.on('pageerror',e=>{errs.push(e.message);console.error(e.message)})
   await p.route('**/*',route=>{
    const u=new URL(route.request().url())
    if(!u.href.startsWith(url)){errs.push(u.href);return route.abort()}
    const f=path.join(root,u.pathname.slice(new URL(url).pathname.length)+(u.pathname.endsWith('/')?'index.html':''))
    if(!fs.existsSync(f)){errs.push(u.href);return route.abort()}
    return route.fulfill({path:f})
   })
   const base=url+(lang==='en'?'':'it/')
   await p.goto(base)
   const l=id=>p.locator('#'+id)
   const txt=id=>l(id).textContent()
   const val=id=>l(id).inputValue()
   assert.equal(await p.locator('html').getAttribute('lang'),lang)
   assert.equal(await p.locator('link[rel=canonical]').getAttribute('href'),base)
   assert.equal(await p.locator('meta[property="og:image"]').getAttribute('content'),base+'main.png')
   assert.equal(await p.locator('h1').count(),1)
   assert.equal(await p.locator('h1').textContent(),await p.locator('meta[property="og:title"]').getAttribute('content'))
   assert.equal(await l('thresh').isVisible(),enabled)
   assert.equal(await p.locator('#bars i').count(),112)
   assert.equal(await p.locator('#runData tr').count(),112)
   assert.equal(await p.locator('#clock i').count(),24)
   assert.equal(await txt('diff'),lang==='en'?'+13.7 °C':'+13,7 °C')
   assert.equal(await txt('mag'),lang==='en'?'−0.5 °C':'−0,5 °C')
   assert.equal(await txt('selectedTime'),'01.01.2022 · 09:00 CET'.replace(enabled?' · ':'__',' '))
   for(const width of widths){
    await p.setViewportSize({width,height:1000})
    const large=await p.evaluate(()=>Array.from(document.querySelectorAll('p,h1,h2,h3,nav,.row,table,button,.cards b,.cards strong,body,html')).filter(e=>e.clientWidth>0&&e.scrollWidth-e.clientWidth>2).map(e=>[e.tagName,e.id,e.scrollWidth-e.clientWidth,e.innerText.slice(0,48)]))
    assert.deepEqual(large,[],lang+' '+width+' '+JSON.stringify(large))
    if(enabled&&process.env.QA_IMAGES&&(width===390||width===1170)){
     await p.waitForTimeout(130)
     await p.screenshot({path:'work/'+lang+'-'+width+'.png'})
    }
   }
   if(enabled){
    const values=await p.evaluate(all=>all.map(([first,second])=>{
      document.getElementById('first').value=first;document.getElementById('second').value=second
      document.getElementById('second').dispatchEvent(new Event('change'))
      return Array.from(document.querySelectorAll('#cross button')).map(e=>e.textContent)
    }),pairs)
    assert.deepEqual(values,pairs.map(r=>r.slice(5,14)))
    const tests=await p.evaluate(()=>{
      const results=[]
      for(const w of document.getElementById('winter').options)for(const t of document.getElementById('thresh').options){
        const threshold=document.getElementById('thresh')
        document.getElementById('winter').value=w.value
        threshold.value=t.value
        threshold.dispatchEvent(new Event('change'))
        results.push([w.value,t.value,Array.from(document.getElementById('event').options).map(o=>o.text.split(' h')[0])])
      }
      return results
    })
    for(const [s,t,lengths] of tests)assert.deepEqual(lengths,events.filter(r=>(s==='all'||r[0].startsWith(s))&&+r[1]*10===+t).map(r=>r[2]))
    await l('resetRun').click()
    await l('reset').click()
    assert.equal(await val('scrub'),'58')
    await l('earlier').click();assert.equal(await val('scrub'),'57')
    await l('later').click();assert.equal(await val('scrub'),'58')
    await l('scrub').press('End')
    assert.equal(await val('scrub'),'112')
    assert((await txt('selectedTime')).includes('03.01.2022 15:00'))
    await l('bars').click({position:{x:1,y:8}})
    assert.equal(await val('scrub'),'1')
    assert((await txt('selectedTime')).includes('30.12.2021 00:00'))
    await l('period').selectOption('m02')
    assert.equal(await p.locator('#day option').count(),226)
    await p.locator('#cross [data-cell="2"]').click()
    assert.equal(await p.locator('#day option').count(),98)
    await l('next').click();await l('prev').click()
    await l('thresh').selectOption('10')
    assert.equal(await p.locator('#bars i').count(),91)
    for(const [button,count] of [['saveRun',91],['saveSelection',98]]){
      const incoming=p.waitForEvent('download');await l(button).click()
      const file=await incoming
      const raw=fs.readFileSync(await file.path(),'utf8').trim().split(/\r?\n/)
      assert.equal(raw.length,count+1);assert(raw.slice(1).every(s=>s.endsWith('Source: MeteoSwiss')))
      await file.delete()
    }
    await l('event').selectOption('1')
    await l('scrub').press('Home')
    const share=await l('linkClock').getAttribute('href')
    await p.goto(share)
    for(const key of ['day','event','scrub','first','second','thresh','period'])assert.equal(await val(key),new URL(share).searchParams.get(key))
    const other=lang==='en'?'it':'en'
    await p.locator('#langs a[lang='+other+']').click()
    assert.equal(await p.locator('html').getAttribute('lang'),other)
    assert.equal(await p.locator('#day option').count(),98)
    assert.equal(await val('scrub'),'1')
    await p.goto(base+'?thresh=xx&first=999&day=bad&cell=0&event=77777&scrub=-9&second=15')
    assert.equal(await val('first'),'8')
    assert.equal(await val('scrub'),'58')
    assert.equal(await p.locator('#day option').count(),38)
   }
   assert.deepEqual(errs,[])
   console.log(lang,enabled?'interactive, 576 hour pairs and 36 winter threshold combinations':'static',widths.length,'viewports passed')
   await p.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message.slice(0,900),e.stack.slice(-350));process.exitCode=1})
