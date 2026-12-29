"""Generate both static pages, discovery record and local data tables."""
from datetime import datetime
from html import escape
import json
from string import Template
from extract import ROOT, WEB, DOC, SRC, SLUG, GIT, HF, HUB, SMN, CATALOG, TIMES, TERMS, CC, PERIODS, SITES, CREDIT, save
from analysis import make,read,tenth,WINTERS,HOURS
from figure import LANGS,fmt,mast
from language import content

BULLETIN='https://www.meteosvizzera.admin.ch/dam/jcr%3Ad951c86e-34d3-46a1-acb7-b1e172e56d4f/alpenbulletin_winter-2026_IT_20260527_HighRes.pdf#page=10'
FILES=['hours','days','runs','clock','spot']
COUNTS=[17328,722,1171,24,6]
CREDITS='Taza Research. Source: MeteoSwiss · SwissMetNet MAG, OTL, CIM · CC BY 4.0.'
SOURCES=[
('SwissMetNet · MeteoSwiss','SwissMetNet · MeteoSvizzera',CATALOG),
('Stations and coordinates','Stazioni e coordinate',SMN+'ogd-smn_meta_stations.csv'),
('Parameters and units','Parametri e unità di misura',SMN+'ogd-smn_meta_parameters.csv'),
('Time intervals','Intervalli di misura',TIMES),
('Data licence','Licenza dei dati',TERMS),
('Alpine climate bulletin · pp. 10–11 · IT','Bollettino sul clima delle Alpi · pp. 10–11',BULLETIN)]


def raw(o):
    return json.dumps(o,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')


def row(cells):
    return '<tr><th scope="row">'+str(cells[0])+'</th>'+''.join('<td>'+str(v)+'</td>' for v in cells[1:])+'</tr>'


def opts(items,selected):
    return ''.join(f'<option value="{key}"'+(' selected' if key==selected else '')+'>'+escape(str(txt))+'</option>' for key,txt in items)


def build_page(data,lang):
    w=content(lang)
    it=lang=='it'
    url=HUB+('it/' if it else '')
    p='../' if it else ''
    tableNames=w['rows']
    sources=[dict(name=r[int(it)],url=r[2]) for r in SOURCES]
    schema={
        '@context':'https://schema.org','@type':'Dataset','name':w['title'],'description':w['dek'],'url':url,
        'inLanguage':lang,'image':url+'main.png','creator':{'@type':'Organization','name':'Taza Research','url':'https://taza.ae/research/'},
        'license':CC,'usageInfo':url+'#reuse','creditText':CREDITS.replace(CREDIT,w['credits']),'isBasedOn':CATALOG,
        'datePublished':'2026-12-29','temporalCoverage':[f'{year}-12-01/{year+1}-02-'+('29' if (year+1)%4==0 else '28') for year in PERIODS],
        'spatialCoverage':[{'@type':'Place','name':r['station_name']+', Ticino','geo':{'@type':'GeoCoordinates','latitude':float(r['station_coordinates_wgs84_lat']),'longitude':float(r['station_coordinates_wgs84_lon']),'elevation':int(float(r['station_height_masl']))}} for r in read(SRC/'stations.csv')],
        'variableMeasured':'Temperatura media oraria a due metri, °C' if it else 'Hourly mean air temperature 2 m above ground, °C',
        'distribution':[{'@type':'DataDownload','name':label,'contentUrl':HUB+key+'.csv','encodingFormat':'text/csv'} for key,label in zip(FILES,tableNames)]}
    runs=read(WEB/'runs.csv')
    lead=runs[0]
    hours=read(WEB/'hours.csv')
    peak=next(r for r in hours if r['end_utc']=='2022-01-01T08:00Z')
    start=next(i for i,r in enumerate(hours) if r['end_utc']=='2021-12-29T23:00Z')
    trace=hours[start:start+int(lead['hours'])]
    clock=read(WEB/'clock.csv')
    years=read(DOC/'winters.csv')
    vals=['mag_c','otl_c','cim_c']
    def temps(r):
        return [fmt(tenth(r[k]),lang,True) for k in vals]
    def stamp(dt):
        return datetime.fromisoformat(dt).strftime('%d.%m.%Y %H:%M')
    def opt(hour):
        return opts([(h,f'{h:02}:00') for h in HOURS],hour)
    def chartbar(h,v):
        cls='a' if h==8 else 'b' if h==15 else ''
        mark=f'<b>{v}</b>' if cls else ''
        return f'<i class="{cls}" title="{h:02}:00 · {v}"><em style="height:{v/304*97:.3f}%">{mark}</em><span>{h:02}</span></i>'
    def runbar(r):
        current=' class="current"' if r==peak else ''
        gap=tenth(r['cim_minus_mag_c'])
        return f'<i{current} style="height:{gap/150*100:.4f}%"></i>'
    def th(text):
        return '<th scope="col">'+text+'</th>'
    mx='<thead><tr>'+''.join(map(th,['08 → 15','CIM',w['tie'],'MAG']))+'</tr></thead><tbody>'+row(['CIM',38,1,265])+row([w['tie'],0,0,6])+row(['MAG',0,0,412])+'</tbody>'
    longest=[next(r for r in runs if r['lower_bound_c']==v) for v in ('0.1','1.0','3.0','5.0')]
    optsYear=[('all',w['all'])]+[(y,s) for y,s in zip(PERIODS,WINTERS)]
    jslabels=['per','cases','one','tie','total','station','gap','dates','step','decimal','noHours','credits','split','site','count']
    jan=''
    for r in hours:
        if r['date_cet'][5:]!='01-01' or r['end_hour_cet']!='9':
            continue
        v=tenth(r['cim_minus_mag_c'])
        size=abs(v)/210*100
        x=30 if v>0 else 30-size
        cls='pos' if v>0 else 'neg'
        jan+='<div><span>'+r['date_cet'][:4]+'</span><i><em class="'+cls+f'" style="left:{x:.3f}%;width:{size:.3f}%"></em></i><b>'+fmt(v,lang,True)+' °C</b></div>'
    extra=dict(lang=lang,janRows=jan,homeUrl=HUB,itUrl=HUB+'it/',url=url,imageUrl=url+'main.png',
        locale='it_CH' if it else 'en_GB',otherLocale='en_GB' if it else 'it_CH',git=GIT,hf=HF,cc=CC,
        schema=raw(schema),style=(ROOT/'style.css').read_text(),app=(ROOT/'app.js').read_text(),
        series=raw([[str(d),day] for d,day in data.items()]),labels=raw({k:w[k] for k in jslabels}),
        mast=mast(lang,'METEO' if it else 'WEATHER'),contextUrl=BULLETIN,bulletin=sources[-1]['name']+' ↗',
        langsNav=''.join('<a href="'+path+'" lang="'+key+'" hreflang="'+key+'" aria-label="'+label+'"'+(' aria-current="page"' if lang==key else '')+'>'+key.upper()+'</a>' for key,path,label in [('en',p or './','English'),('it','./' if it else 'it/','Italiano')]),
        thresholdOptions=opts([(1,w['any']),(10,'≥ 1 °C'),(30,'≥ 3 °C'),(50,'≥ 5 °C')],1),
        winters=opts(optsYear,'all'),periods=opts(optsYear+[('m'+m,n) for m,n in zip(['12','01','02'],w['months'])],'all'),
        am=opt(8),pm=opt(15),initialBars=''.join(runbar(r) for r in trace),
        startLabel=stamp(lead['first_end_cet']),endLabel=stamp(lead['last_end_cet']),
        mag=temps(peak)[0]+' °C',otl=temps(peak)[1]+' °C',cim=temps(peak)[2]+' °C',
        altitude='1 661' if it else '1,661',peakVal=fmt(137,lang,True)+' °C',
        runData=''.join(row([r['date_cet']+' '+r['end_hour_cet'].zfill(2)+':00']+temps(r)+[fmt(tenth(r['cim_minus_mag_c']),lang,True)]) for r in trace),
        longest=''.join(row(['≥ '+fmt(tenth(r['lower_bound_c']),lang),r['hours'],stamp(r['first_end_cet']),stamp(r['last_end_cet'])]) for r in longest),
        spotRows=''.join(row([r['time_cet']]+temps(r)) for r in read(WEB/'spot.csv')),meanRow=row([w['mean']]+temps(peak)),
        initialClock=''.join(chartbar(i,int(r['cim_warmer'])) for i,r in enumerate(clock,1)),
        hourRows=''.join(row([f'{i:02}:00',r['cim_warmer'],r['tie'],r['mag_warmer']]) for i,r in enumerate(clock,1)),
        matrix=mx,seasonRows=''.join(row([r['winter'],r['dates'],r['cim_warmer_first'],r['cim_warmer_second'],r['cim_then_cim']]) for r in years),
        seasonTotal=row([w['total'],722,304,38,38]),
        gallery=''.join(f'<figure><a href="{name}.png"><img src="{name}.png" width="2400" height="2400" loading="lazy" alt="'+escape(w[name+'Alt'])+'"></a><figcaption><b>'+heading+'</b><br><a download href="'+name+'.png">PNG ↓</a><a download href="'+name+'.svg">SVG ↓</a></figcaption></figure>' for name,heading in zip(['main','clock','spot'],w['graphicNames'])),
        csvLinks=''.join(f'<a download href="{p}{key}.csv"><span>{label}</span><small>{count} · CSV ↓</small></a>' for key,label,count in zip(FILES,tableNames,COUNTS)),
        sourceList=''.join('<li><a href="'+s['url']+'">'+s['name']+' ↗</a></li>' for s in sources))
    page=Template((ROOT/'page.html').read_text()).substitute(**{k:escape(v) for k,v in w.items() if isinstance(v,str)},**extra)
    dest=WEB/('it' if it else '')
    dest.mkdir(parents=True,exist_ok=True)
    assert page.count('<!--archive-link-->')==page.count('<style>')==1
    assert page.count('User-Agent header.')==int(not it)
    (dest/'index.html').write_text(page,encoding='utf8')
    if not it:
        lab=[SLUG,None,w['title'],w['dek'],'main.png',w['mainAlt'],CREDITS,CATALOG,[[name+'.csv',n,label] for name,n,label in zip(FILES,COUNTS,tableNames)]]
        save(ROOT/'lab.json',lab)
        story=dict(id=SLUG,category='Weather lab',title=w['title'],dek=w['dek'],period='Winters 2018/19 to 2025/26',
                stat='112',unit='consecutive hourly means higher at Cimetta than at Magadino / Cadenazzo across New Year 2022',question=w['edit'],alt=w['mainAlt'],
                caption=w['runIntro'],sections=[dict(title=w[h],paragraphs=[w[k] for k in keys]) for h,keys in [
                    ('runTitle',['lead','lead2']),('edit',['cuts']),('spotTitle',['spotIntro','spotText']),('clockTitle',['clockIntro','clockText'])]],
                method=w['methodText']+' '+w['timeText'],limits=w['limits']+' '+w['choice'],credit=CREDITS,sources=sources)
        save(ROOT/'story.json',story)
        save(WEB/'story.json',story)


if __name__=='__main__':
    data=make()
    for lang in LANGS:
        build_page(data,lang)
