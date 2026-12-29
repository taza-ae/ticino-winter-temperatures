"""Verify the publication independently, without importing the generator."""
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
from collections import Counter
import hashlib
import json
import struct
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit

ROOT=Path(__file__).resolve().parent
URL='https://taza.ae/research/satellite/ticino-winter-temperatures/'


def table(name):
    with (ROOT/name).open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))


def gap(r):
    return D(r['cim_c'])-D(r['mag_c'])


def sign(n):
    return 'tie' if n==0 else 'mag' if n<0 else 'cim'


def matched():
    for line in (ROOT/'INPUTS.sha256').read_text().splitlines():
        sha,path=line.split('  ')
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
    source={}
    for r in table('src/measurements.csv'):
        t=datetime.strptime(r['reference_timestamp'],'%d.%m.%Y %H:%M')
        key=(t,r['station_abbr'])
        assert key not in source and r['tre200h0']
        source[key]=D(r['tre200h0'])
    assert len(source)==51984
    hourly=table('public/hours.csv')
    expected=[]
    for y in range(2018,2026):
        t=datetime(y,12,1)
        while t<datetime(y+1,3,1):
            expected.append(t)
            t+=timedelta(hours=1)
    assert len(hourly)==len(expected)==17328
    for t,row in zip(expected,hourly):
        assert row['end_utc']==t.strftime('%Y-%m-%dT%H:%MZ')
        assert row['date_cet']==t.date().isoformat() and int(row['end_hour_cet'])==t.hour+1
        for site in ['MAG','OTL','CIM']:
            assert D(row[site.lower()+'_c'])==source.pop((t,site))
        assert gap(row)==D(row['cim_minus_mag_c']) and sign(gap(row))==row['warmer']
    assert not source
    assert Counter(r['warmer'] for r in hourly)=={'cim':4647,'mag':12586,'tie':95}
    assert max(map(gap,hourly))==D('13.7') and min(map(gap,hourly))==D('-14.9')
    peak=[r for r in hourly if gap(r)==D('13.7')]
    assert len(peak)==1 and peak[0]['end_utc']=='2022-01-01T08:00Z'
    for k in ('MAG','CIM','OTL'):
        src=[r for r in table('src/spot.csv') if r['station_abbr']==k]
        assert len(src)==6
        samples=[D(r['tre200s0']) for r in src]
        assert (sum(samples)/6).quantize(D('0.1'))==D(peak[0][k.lower()+'_c'])
        for ref,published in zip(src,table('public/spot.csv')):
            assert datetime.strptime(ref['reference_timestamp'],'%d.%m.%Y %H:%M').strftime('%Y-%m-%dT%H:%MZ')==published['utc']
            assert D(published[k.lower()+'_c'])==D(ref['tre200s0'])
            assert gap(published)==D(published['cim_minus_mag_c'])
    print('51,984 hourly values, 18 spot readings and peak hour verified.')
    return hourly,expected


def episodes(hourly,times):
    published=table('public/runs.csv')
    assert len(published)==1171
    for k,n,record in [('0.1',388,112),('1.0',349,91),('3.0',245,84),('5.0',189,22)]:
        subset=[r for r in published if r['lower_bound_c']==k]
        eligible=[(t,gap(r)) for t,r in zip(times,hourly) if gap(r)>=D(k)]
        # Subtract the sequence number in hours. Each consecutive run has a constant offset.
        sets=[[item[1] for item in block] for _,block in groupby(enumerate(eligible),lambda x:x[1][0]-timedelta(hours=x[0]))]
        sets.sort(key=len,reverse=True)
        assert len(sets)==len(subset)==n and len(sets[0])==record
        def utc(row,col):
            return datetime.fromisoformat(row[col]).astimezone(timezone.utc).replace(tzinfo=None)
        for actual,row in zip(sets,subset):
            assert len(actual)==int(row['hours'])
            assert actual[0][0]==utc(row,'first_end_cet') and actual[-1][0]==utc(row,'last_end_cet')
            assert min(v for t,v in actual)==D(row['min_gap_c'])
            assert max(v for t,v in actual)==D(row['max_gap_c'])
            assert max(actual,key=lambda x:x[1])[0]==utc(row,'first_max_end_cet')
    print('All 1,171 runs across four minimum differences independently reconstructed.')


def clocks(hourly):
    byday={d:list(rows) for d,rows in groupby(hourly,key=lambda r:r['date_cet'])}
    days=table('public/days.csv')
    assert len(days)==len(byday)==722
    for day in days:
        clock=byday[day['date_cet']]
        assert len(clock)==24
        for k in ['08','15']:
            r=clock[int(k)-1]
            for site in ['mag','cim','otl','cim_minus_mag']:
                assert day[site+'_'+k+'_c']==r[site+'_c']
            assert day['warmer_'+k]==r['warmer']
        gaps=list(map(gap,clock))
        assert sum(g>0 for g in gaps)==int(day['hours_cim_warmer'])
        assert max(gaps)==D(day['max_cim_minus_mag_c'])
        assert gaps.index(max(gaps))+1==int(day['first_hour_at_maximum'])
    for h,r in enumerate(table('public/clock.csv')):
        gaps=[gap(clock[h]) for clock in byday.values()]
        for val,label in [('mag','mag_warmer'),('cim','cim_warmer'),('tie','tie')]:
            assert sum(sign(x)==val for x in gaps)==int(r[label])
        for threshold in [1,3,5]:
            assert sum(x>=threshold for x in gaps)==int(r[f'cim_at_least_{threshold}c_warmer'])
    for f in ['pairs','months','winters']:
        records=table('docs/'+f+'.csv')
        assert len(records)==dict(pairs=576,months=3,winters=8)[f]
        for r in records:
            a=int(r['first_hour_cet'])-1
            b=int(r['second_hour_cet'])-1
            subset=[clock for d,clock in byday.items() if
                    ('month' not in r or int(d[5:7])==int(r['month'])) and ('winter' not in r or r['winter']==clock[0]['winter'])]
            groups=Counter(x[a]['warmer']+'_then_'+x[b]['warmer'] for x in subset)
            assert all(int(r[key])==groups[key] for key in r if '_then_' in key)
            assert len(subset)==int(r['dates'])
            assert sum(x[a]['warmer']=='cim' for x in subset)==int(r['cim_warmer_first'])
            assert sum(x[b]['warmer']=='cim' for x in subset)==int(r['cim_warmer_second'])
    print('722 dates, 24 hours, 8 winter and 3 month summaries, 576 pairings verified.')


class Page(HTMLParser):
    def __init__(self,html):
        super().__init__()
        self.links=[]
        self.ids=set()
        self.feed(html)
    def handle_starttag(self,tag,items):
        attrs=dict(items)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids
            self.ids.add(attrs['id'])
        self.links.extend(attrs[k] for k in ['src','href'] if k in attrs)


def pages():
    for lang in ['en','it']:
        suffix='' if lang=='en' else 'it/'
        root=ROOT/'public'/suffix
        html=(root/'index.html').read_text()
        doc=Page(html)
        for href in doc.links:
            target=urlsplit(urljoin(URL+suffix,href))
            if not target.path.startswith(urlsplit(URL).path):
                continue
            dest=ROOT/'public'/target.path[len(urlsplit(URL).path):]
            if dest.is_dir():
                dest=dest/'index.html'
            assert dest.is_file(),href
            if target.fragment:
                assert target.fragment in doc.ids,href
        metadata=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html)[1])
        assert metadata['url']==URL+suffix and metadata['inLanguage']==lang and metadata['@type']=='Dataset'
        assert 'identifier' not in metadata and 'sameAs' not in metadata
        assert html.count('<style>')==html.count('<!--archive-link-->')==1 and html.count('User-Agent header.')==int(lang=='en')
        for name in ('main','clock','spot'):
            ET.parse(root/(name+'.svg'))
            assert struct.unpack('>II',(root/(name+'.png')).read_bytes()[16:24])==(2400,2400)
    lab=json.loads((ROOT/'lab.json').read_text())
    assert lab[0]=='ticino-winter-temperatures' and lab[1] is None
    assert [(name,n) for name,n,label in lab[8]]==[('hours.csv',17328),('days.csv',722),('runs.csv',1171),('clock.csv',24),('spot.csv',6)]
    for file,count,_ in lab[8]:
        assert len(table('public/'+file))==count
    print('EN and IT pages, links, six SVG and PNG pairs, metadata and feed fields verified.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Do not disable Python assertions')
    data,times=matched()
    episodes(data,times)
    clocks(data)
    pages()
