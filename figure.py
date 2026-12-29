"""Bilingual Taza Research charts. Draw only the matched hourly series and check rows."""
from html import escape
from datetime import datetime,timedelta
from extract import ROOT,WEB,SITES,HUB
from analysis import read,tenth,decimal,make

INK='#102B35'
GREY='#46636D'
TEAL='#00766E'
RUST='#BD441B'
PAPER='#F0F6F4'
LINE='#CEDEDB'
WARM='#FFF0D9'
WHITE='#FFFFFF'
LANGS=('en','it')


def fmt(value,lang,sign=False):
    text=decimal(value).replace('-','−')
    if sign and value>0:
        text='+'+text
    return text.replace('.',',') if lang=='it' else text


def mast(lang,section):
    source=(ROOT/'art/mast.svg').read_text()
    desk='Ticino, Switzerland  ·  Eight winters' if lang=='en' else 'Canton Ticino  ·  Otto inverni'
    return source.replace('@@desk@@',desk).replace('@@section@@',section).replace('lang="en"',f'lang="{lang}"')


class Art:
    def __init__(self,lang,title,alt):
        self.lang=lang
        self.w=lambda en,it:it if lang=='it' else en
        self.parts=['<svg xmlns="http://www.w3.org/2000/svg" lang="'+lang+'" width="1200" height="1200" viewBox="0 0 1200 1200" role="img" aria-labelledby="title description" font-family="Helvetica Neue,Arial,sans-serif">',
                    '<title id="title">'+escape(title)+'</title><desc id="description">'+escape(alt)+'</desc>',
                    '<rect width="1200" height="1200" fill="white"/>',mast(lang,self.w('WEATHER','METEO'))]
        self.text(49,160,title,49,760,INK,'start',-1.7)

    def text(self,x,y,t,s=23,b=500,c=INK,a='start',ls=0):
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{s}" font-weight="{b}" fill="{c}" text-anchor="{a}" letter-spacing="{ls}">{escape(str(t))}</text>')

    def rect(self,x,y,w,h,c,r=0):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')

    def line(self,x,y,x2,y2,c=LINE,b=1):
        self.parts.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{c}" stroke-width="{b}" fill="none"/>')

    def save(self,name):
        self.line(50,1083,1150,1083,LINE,2)
        self.text(50,1120,'Taza Research',25,740)
        self.text(1150,1120,self.w('Source: MeteoSwiss','Fonte: MeteoSvizzera')+'  ·  SwissMetNet  ·  CC BY 4.0',23,550,GREY,'end')
        self.text(50,1161,HUB[8:],22,600,TEAL)
        self.text(1150,1161,'2018/19 – 2025/26',22,600,GREY,'end')
        dest=WEB/('it' if self.lang=='it' else '')
        dest.mkdir(exist_ok=True,parents=True)
        (dest/(name+'.svg')).write_text('\n'.join(self.parts+['</svg>'])+'\n',encoding='utf8')


def main(lang):
    it=lang=='it'
    graph=Art(lang,'112 medie orarie, più caldo in vetta ogni volta' if it else '112 hourly averages, all warmer on the ridge',
              'Differenza fra le medie orarie di Cimetta e Magadino / Cadenazzo a cavallo del Capodanno 2022.' if it else 'Differences between hourly means at Cimetta and Magadino / Cadenazzo across New Year 2022.')
    w,t=graph.w,graph.text
    run=read(WEB/'runs.csv')[0]
    assert run['hours']=='112' and run['max_gap_c']=='13.7'
    begin=datetime.fromisoformat(run['first_end_cet'])-timedelta(hours=1)
    end=datetime.fromisoformat(run['last_end_cet'])+timedelta(hours=1)
    rows=[r for r in read(WEB/'hours.csv') if begin<=datetime.fromisoformat(r['end_utc'].replace('Z','+00:00'))<=end]
    gaps=[tenth(r['cim_minus_mag_c']) for r in rows]
    assert len(gaps)==114 and gaps[0]==gaps[-1]==-4 and min(gaps[1:-1])==4
    peak=gaps.index(max(gaps))
    t(50,211,w('Hourly mean air temperature at Cimetta (1,661 m) minus Magadino / Cadenazzo (203 m).','Temperatura media oraria a Cimetta (1 661 m) meno quella di Magadino / Cadenazzo (203 m).'),24,500,GREY)
    t(50,247,w('The longest run of positive gaps in eight winters. Each bar represents one hour.','La serie positiva più lunga in otto inverni. Ogni barra rappresenta un’ora.'),24,500,GREY)
    t(50,316,w('How much warmer was the ridge?','Di quanto era più calda la vetta?'),31,720)
    t(1150,316,w('Time at the end of each hour · CET','Ora di fine intervallo · CET'),21,550,GREY,'end')
    left,step=115,9
    start=left+step
    for h in [0,5,10,15]:
        y=690-h*21
        graph.line(left,y,1141,y)
        t(97,y+8,str(h)+'°',21,560,GREY,'end')
    for i,(n,r) in enumerate(zip(gaps,rows)):
        x=left+step*i
        graph.rect(x+0.55,690-max(n,0)*2.1,7.9,abs(n)*2.1,RUST if i==peak else (TEAL if n>0 else GREY),1.3)
    for j,day in enumerate(w(['30 Dec','31 Dec','1 Jan','2 Jan','3 Jan'],['30 dic','31 dic','1 gen','2 gen','3 gen'])):
        x=start+j*24*step
        graph.line(x,702,x,716,GREY)
        t(x+step*(12 if j!=4 else 8),743,day,23,700,INK,'middle')
    graph.line(start+112*step,702,start+112*step,716,GREY)
    px=left+peak*step+step/2
    graph.line(px,690-gaps[peak]*2.1-4,px,368,RUST,2)
    t(px+13,367,fmt(gaps[peak],lang,True)+' °C',28,750,RUST)
    t(50,791,w('First hour ending 30 Dec 2021 at 00:00. Last hour ending 3 Jan 2022 at 15:00.','Prima ora conclusa il 30 dicembre 2021 alle 00:00, ultima il 3 gennaio 2022 alle 15:00.'),23,560,GREY)
    graph.rect(50,827,1100,181,PAPER,18)
    t(76,870,w('Peak gap on 1 January 2022, hour ending at 09:00','Divario massimo il 1° gennaio 2022, ora terminata alle 09:00'),30,710)
    for i,(code,name) in enumerate(zip(SITES,['Magadino / Cadenazzo','Locarno / Monti','Cimetta'])):
        x=[264,641,964][i]
        if i:graph.line([0,465,822][i],897,[0,465,822][i],986,LINE,2)
        t(x,924,name,23,580,GREY,'middle')
        t(x,975,fmt(tenth(rows[peak][code.lower()+'_c']),lang,True)+' °C',42,750,RUST if i==2 else TEAL,'middle',-1.1)
    t(50,1051,w('Cimetta and Magadino are 11.8 km apart. This comparison alone cannot establish an inversion.','Cimetta e Magadino distano 11,8 km. I dati da soli non dimostrano un’inversione termica.'),22,520,GREY)
    graph.save('main')


def hours(lang):
    it=lang=='it'
    graph=Art(lang,'Cimetta più calda 304 volte alle 08:00' if it else 'A warmer ridge on 304 mornings',
              'Giorni con media oraria più alta in vetta per ora e per mese.' if it else 'Winter dates when the ridge had the higher hourly mean, by hour and month.')
    w,t=graph.w,graph.text
    rows=read(WEB/'clock.csv')
    months=read(ROOT/'docs/months.csv')
    values=[int(r['cim_warmer']) for r in rows]
    assert max(values)==304 and min(values)==38
    t(50,210,w('Cimetta (1,661 m) was warmer than Magadino / Cadenazzo (203 m) on 38 afternoons at 15:00.','Alle 15:00 Cimetta (1 661 m) ha superato Magadino / Cadenazzo (203 m) solo in 38 casi.'),24,520,GREY)
    t(50,249,w('All 38 dates also had a warmer ridge at 08:00. Both times refer to the hour just ended.','In tutti e 38 i giorni era già più calda alle 08:00. Si confrontano le medie dell’ora appena finita.'),24,520,GREY)
    t(50,315,w('Days with a warmer ridge, out of 722','Giorni con la vetta più calda su 722'),31,730)
    t(1150,315,w('End of hour · CET','Fine dell’ora · CET'),22,600,GREY,'end')
    for n in [0,100,200,300]:
        y=675-n*0.94
        graph.line(112,y,1143,y)
        t(97,y+7,n,21,560,GREY,'end')
    for i,v in enumerate(values):
        x=114+i*43
        h=v*0.94
        color=RUST if i==14 else (TEAL if i==7 else '#77BAAD')
        graph.rect(x,675-h,35,h,color,3)
        t(x+17.5,709,f'{i+1:02}',20,730 if i in (7,14) else 500,INK,'middle')
        if i in (7,14):t(x+17.5,660-h,v,26,750,color,'middle')
    graph.rect(50,748,1100,240,PAPER,18)
    t(78,792,w('February went from 98 mornings to zero afternoons','A febbraio si passa da 98 mattine a zero pomeriggi'),29,730)
    for i,(r,name) in enumerate(zip(months,w(['December','January','February'],['Dicembre','Gennaio','Febbraio']))):
        x=235+365*i
        if i:graph.line(x-182.5,824,x-182.5,964,LINE,2)
        t(x,850,name+' · '+r['dates']+w(' days',' giorni'),23,600,GREY,'middle')
        for j in (0,1):
            a=x+(-71 if not j else 71)
            t(a,913,[r['cim_warmer_first'],r['cim_warmer_second']][j],45,730,[TEAL,RUST][j],'middle')
            t(a,951,['08:00','15:00'][j],22,610,GREY,'middle')
    t(50,1033,w('The chart highlights the highest and lowest counts among the 24 hours. Adjacent hours differ.','Le ore evidenziate hanno il conteggio più alto e più basso. I risultati variano con l’ora scelta.'),22,560,GREY)
    t(50,1062,w('In February, Cimetta was warmer on three dates at 14:00. The stations are 11.8 km apart.','A febbraio Cimetta era più calda tre volte alle 14:00. Le stazioni distano 11,8 km.'),22,560,GREY)
    graph.save('clock')


def spot(lang):
    it=lang=='it'
    graph=Art(lang,'Alle nove era già sopra zero' if it else 'Above zero at nine, below zero on average',
              'Le sei misure usate per la media oraria delle 09:00 del 1° gennaio 2022.' if it else 'Six readings behind the hourly mean ending at 09:00 on 1 January 2022.')
    w,t=graph.w,graph.text
    rows=read(WEB/'spot.csv')
    t(50,210,w('On 1 January 2022, only the last of six readings at Magadino / Cadenazzo was above zero.','A Magadino / Cadenazzo il 1° gennaio 2022 solo l’ultima delle sei misure ha superato lo zero.'),25,540,GREY)
    t(50,247,w('The mean for the hour ending at 09:00 was −0.5 °C. The reading right at 09:00 was +0.3 °C.','La media dell’ora terminata alle 09:00 era −0,5 °C. Il valore istantaneo alle 09:00 era +0,3 °C.'),25,540,GREY)
    t(50,320,w('Air temperature 2 m above ground','Temperatura dell’aria a 2 m dal suolo'),30,740)
    t(1150,320,w('Magadino / Cadenazzo · 203 m','Magadino / Cadenazzo · 203 m'),23,570,GREY,'end')
    graph.line(68,449,1130,449,GREY,2)
    t(93,436,'0 °C',22,570,GREY)
    for i,r in enumerate(rows):
        x=168+i*173
        n=tenth(r['mag_c'])
        c=RUST if n>0 else TEAL
        graph.rect(x-41,449-max(n,0)*13,82,13*abs(n),c,4)
        t(x,449-13*n+(-14 if n>0 else 39),fmt(n,lang,True)+'°',29,720,c,'middle')
        t(x,689,r['time_cet'],25,640,GREY,'middle')
    graph.rect(50,732,1100,263,PAPER,18)
    for i,s in enumerate(w(['1 January 2022 · CET','Mean for the hour','At 09:00'],['1° gennaio 2022 · CET','Media oraria','Alle 09:00'])):
        t([74,750,1115][i],783,s,25,640,GREY,'start' if i==0 else 'end')
    values=[r for r in read(WEB/'hours.csv') if r['end_utc']=='2022-01-01T08:00Z'][0]
    for i,(key,name) in enumerate(zip(['mag_c','otl_c','cim_c'],['Magadino / Cadenazzo','Locarno / Monti','Cimetta'])):
        y=843+58*i
        graph.line(77,y-39,1123,y-39)
        t(76,y,name,26,630)
        t(750,y,fmt(tenth(values[key]),lang,True)+' °C',29,730,TEAL,'end')
        t(1115,y,fmt(tenth(rows[-1][key]),lang,True)+' °C',29,730,RUST,'end')
    t(50,1036,w('MeteoSwiss uses six readings, ten minutes apart. The last one also labels the hour.','MeteoSvizzera usa sei valori a intervalli di dieci minuti. L’ultimo dà l’orario alla media.'),22,540,GREY)
    t(50,1065,w('The gap between ridge and plain was 13.7 °C for the hour and 14.1 °C at the final reading.','Fra vetta e piano lo scarto era di 13,7 °C per la media oraria e di 14,1 °C per l’ultima misura.'),22,540,GREY)
    graph.save('spot')


if __name__=='__main__':
    make()
    for language in LANGS:
        main(language)
        hours(language)
        spot(language)
