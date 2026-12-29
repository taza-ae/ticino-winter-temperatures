const { chromium } = require('playwright')
const fs = require('node:fs'), path = require('node:path')
const targets=['public','public/it'].flatMap(dir=>['main','clock','spot'].map(name=>[dir+'/'+name,1200]))
;(async()=>{
 const browser=await chromium.launch(process.env.BROWSER_BIN?{executablePath:process.env.BROWSER_BIN}:{})
 try{
  for(const [name,height] of targets){
  const page=await browser.newPage({viewport:{width:1200,height},deviceScaleFactor:2})
  await page.setContent('<!doctype html><html lang="en"><meta charset="utf-8"><body style="margin:0"><main>'+fs.readFileSync(path.join(__dirname,name+'.svg'),'utf8')+'</main></body></html>')
  const errs=await page.evaluate(height=>{
    const ts=[...document.querySelectorAll('main text')],bad=[]
    for(const [i,node] of ts.entries()){
      const a=node.getBoundingClientRect()
      if(a.x<0||a.right>1200||a.y<0||a.bottom>height)bad.push(node.textContent)
      for(const f of ts.slice(i+1)){
        const b=f.getBoundingClientRect()
        if(Math.min(a.right,b.right)>Math.max(a.x,b.x)&&Math.min(a.bottom,b.bottom)>Math.max(a.y,b.y))bad.push([node.textContent,f.textContent])
      }
    }
    return bad
  },height)
  if(errs.length)throw Error(JSON.stringify(errs))
  await page.locator('main>svg').screenshot({path:path.join(__dirname,name+'.png')})
  await page.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
