// External test dependency: playwright-core and local Chrome. No network calls to papers.
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const base=process.env.LAB_URL || 'http://127.0.0.1:8771'
async function check(){
  const browser=await chromium.launch({channel:'chrome',headless:true})
  const fail=[]
  try{
    for(const width of [1280,390]){
      const p=await browser.newPage({viewport:{width,height:900}})
      p.setDefaultTimeout(5000)
      p.on('pageerror',e=>fail.push(String(e)))
      p.on('response',r=>{if(r.status()>=400)fail.push(r.url())})
      const paths=['','/map',...['idea','poc','thesis','references','knowledge','future'].map(page=>'/forecast/'+page)]
      for(const route of paths){
        await p.goto(base+route)
        await p.waitForSelector('main h1')
        for (const href of await p.locator('a[href^="/"]').evaluateAll(links=>links.map(a=>a.getAttribute('href')))){
          assert.ok(href==='/' || paths.includes(href.split('#')[0]), 'Unexpected route '+href)
        }
        if(route.endsWith('poc')){
          await p.waitForSelector('output')
          const [key,value,orig,lines]=["delay","6","2",367]
            await p.selectOption('#'+key,value)
            await p.waitForFunction(s=>location.search.includes(s),key+'='+value)
            for(const v of await p.locator('#view option').evaluateAll(opts=>opts.map(o=>o.value))){
              await p.selectOption('#view',v)
              await p.locator('input[type=range]').press('Home')
              assert.ok((await p.innerText('output')).length>3)
            }
            for(const id of ['download','csv']){
              const [result]=await Promise.all([p.waitForEvent('download'),p.click('#'+id)])
              const content=fs.readFileSync(await result.path(),'utf8')
              if(id==='download')assert.equal(String(JSON.parse(content).parameters[key]),value)
              else assert.equal(content.trim().split('\n').length,lines)
            }
            await p.click('button[type="reset"]')
            await p.waitForFunction(s=>location.search.includes(s),key+'='+orig)
        }
        if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))fail.push([width,route,'overflow'])
        if(process.env.LAB_SHOTS && width===1280 && (!route||route.endsWith('poc'))){
          await p.evaluate(()=>scrollTo(0,0))
          await p.screenshot({path:process.env.LAB_SHOTS+'/'+(route.split('/')[1]||'home')+'.png'})
        }
      }
      console.log(width,paths.length,'pages')
      await p.close()
    }
    assert.deepEqual(fail,[])
  }finally{await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
