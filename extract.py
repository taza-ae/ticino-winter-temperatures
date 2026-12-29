"""Freeze a small subset of MeteoSwiss SwissMetNet source records. Python 3.9+."""
import argparse
import csv
from datetime import date, datetime, timedelta
import hashlib
import io
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
SRC, WEB, DOC = (ROOT/p for p in ('src','public','docs'))
SLUG = 'ticino-winter-temperatures'
HUB = 'https://taza.ae/research/satellite/'+SLUG+'/'
GIT = 'https://github.com/taza-ae/'+SLUG
HF = 'https://huggingface.co/datasets/taza-ae/'+SLUG
SMN = 'https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/'
CATALOG = 'https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-smn'
TERMS = 'https://opendatadocs.meteoswiss.ch/general/terms-of-use'
TIMES = 'https://opendatadocs.meteoswiss.ch/general/download'
CC = 'https://creativecommons.org/licenses/by/4.0/'
SITES = ('MAG','OTL','CIM')
CREDIT = 'Source: MeteoSwiss'
PERIODS = range(2018,2026)
PARTS = ('historical_2010-2019','historical_2020-2029','recent')
SPOT = [datetime(2022,1,1,7)+timedelta(minutes=i*10) for i in range(1,7)]
FMT = '%d.%m.%Y %H:%M'


def dates():
    for winter in PERIODS:
        day = date(winter,12,1)
        while day<date(winter+1,3,1):
            yield day
            day += timedelta(days=1)


def write(path, rows):
    with path.open('w',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(url, interval=''):
    headers = {'Range':'bytes='+interval} if interval else {}
    request = urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(request,timeout=90) as r:
        if interval and (r.status!=206 or not r.headers.get('Content-Range','').startswith('bytes '+interval+'/')):
            raise ValueError('Unexpected range response for '+url)
        result = r.read(18_000_001)
        if len(result)>18_000_000:
            raise ValueError('Unexpected source size for '+url)
    return result


def parse(data):
    return csv.DictReader(io.StringIO(data.decode('cp1252')),delimiter=';')


def metadata(load, dest):
    cols = ['station_'+k for k in ('abbr','name','canton','height_masl','wigos_id','dataowner',
            'coordinates_wgs84_lat','coordinates_wgs84_lon','exposition_en','exposition_it','url_en','url_it')]
    rows = [{k:r[k] for k in cols} for r in parse(load('ogd-smn_meta_stations.csv')) if r['station_abbr'] in SITES]
    assert len(rows)==3
    write(dest/'stations.csv',sorted(rows,key=lambda r:r['station_abbr']))
    cols = ['parameter_'+k for k in ('shortname','description_it','description_en','granularity','decimals','unit')]
    rows = [{k:r[k] for k in cols} for r in parse(load('ogd-smn_meta_parameters.csv'))
            if r['parameter_shortname'] in ('tre200h0','tre200s0')]
    assert len(rows)==2
    write(dest/'parameters.csv',sorted(rows,key=lambda r:r['parameter_shortname']))


def extract(dest, folder=None):
    dest.mkdir(parents=True,exist_ok=True)
    refs = []
    def load(path, spot=False):
        refs.append(SMN+path)
        if folder:
            raw = (folder/Path(path).name).read_bytes()
        elif not spot:
            raw = download(SMN+path)
        else:
            # Published 2020s ten-minute files begin in 2020. Request a limited
            # window around January 2022. The exact date check below is binding.
            req = urllib.request.Request(SMN+path,headers={'Range':'bytes=0-1300'})
            with urllib.request.urlopen(req,timeout=60) as r:
                assert r.status==206
                size = int(r.headers['Content-Range'].split('/')[-1])
                header = r.read(1301).splitlines()[0]
            p = round(size*731/2192)
            tail = download(SMN+path,f'{p-1800000}-{p+1800000}')
            raw = b'\n'.join([header]+tail.splitlines()[1:-1])
        return raw
    metadata(load,dest)
    eligible = {d.strftime('%d.%m.%Y') for d in dates()}
    hours, checks = [], []
    for code in SITES:
        stem = code.lower()+'/ogd-smn_'+code.lower()
        for part in PARTS:
            table = parse(load(stem+'_h_'+part+'.csv'))
            for row in table:
                if row['reference_timestamp'][:10] in eligible:
                    assert row['station_abbr']==code
                    hours.append({k:row[k] for k in ('station_abbr','reference_timestamp','tre200h0')})
        table = parse(load(stem+'_t_historical_2020-2029.csv',True))
        for row in table:
            if row['reference_timestamp'] in {dt.strftime(FMT) for dt in SPOT}:
                assert row['station_abbr']==code
                checks.append({k:row[k] for k in ('station_abbr','reference_timestamp','tre200s0')})
    for rows,n,field,file in [(hours,51984,'tre200h0','measurements'),(checks,18,'tre200s0','spot')]:
        assert len(rows)==n and all(r[field] for r in rows)
        assert len({(r['station_abbr'],r['reference_timestamp']) for r in rows})==n
        rows.sort(key=lambda r:(r['station_abbr'],datetime.strptime(r['reference_timestamp'],FMT)))
        write(dest/(file+'.csv'),rows)
    save(dest/'sources.json',dict(credit=CREDIT,licence=CC,terms=TERMS,reference_times=TIMES,
             collection=CATALOG,timestamps='UTC',encoding='Original CP1252, semicolons. Extract UTF-8, commas.',urls=refs))


def verify(folder=SRC):
    for line in (ROOT/'INPUTS.sha256').read_text().splitlines():
        digest, file = line.split('  ')
        if sha(folder/Path(file).name)!=digest:
            raise ValueError('Source differs from this edition: '+file)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True,help='New empty directory, not src')
    parser.add_argument('--local',type=Path,help='Directory with the 14 source CSVs using original basenames')
    opt=parser.parse_args()
    if opt.output.resolve()==SRC or (opt.output.exists() and list(opt.output.iterdir())):
        parser.error('Choose an empty output directory outside src')
    extract(opt.output,opt.local)
    verify(opt.output)
    print('Selected source rows match the archived edition.')
