"""Match hourly means on fixed CET winter dates. All comparisons use integer tenths."""
import csv
from datetime import datetime, timedelta
from decimal import Decimal
from collections import Counter
from math import radians, sin, cos, asin, sqrt
from statistics import median
from extract import SRC, WEB, DOC, PERIODS, CREDIT, SITES, SPOT, FMT, verify, write, dates

HOURS=range(1,25)
WINTERS=[f'{y}/{str(y+1)[2:]}' for y in PERIODS]


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def tenth(value):
    if not value:
        raise ValueError('No imputation permitted')
    n=Decimal(value)*10
    assert int(n)==n and -600<n<600
    return int(n)


def decimal(n):
    return format(n/10,'.1f')


def season(d):
    y=d.year-(d.month<3)
    return f'{y}/{str(y+1)[2:]}'


def series():
    verify()
    observations={}
    for r in read(SRC/'measurements.csv'):
        station=r['station_abbr']
        dt=datetime.strptime(r['reference_timestamp'],FMT)
        assert station in SITES and dt.minute==0
        # Hour ending 00 UTC = end hour 1 CET. 23 UTC = end hour 24 CET.
        k=dt.date(),dt.hour+1,station
        assert k not in observations
        observations[k]=tenth(r['tre200h0'])
    out={d:[tuple(observations.pop((d,h,s)) for s in SITES) for h in HOURS] for d in dates()}
    assert not observations and len(out)==722
    return out


def positions():
    st={r['station_abbr']:r for r in read(SRC/'stations.csv')}
    def xy(k):
        return [radians(float(st[k]['station_coordinates_wgs84_'+v])) for v in ['lat','lon']]
    rows=[]
    for i,j in [('MAG','OTL'),('MAG','CIM'),('OTL','CIM')]:
        a,b=xy(i)
        c,d=xy(j)
        km=2*6371.0088*asin(sqrt(sin((a-c)/2)**2+cos(a)*cos(c)*sin((b-d)/2)**2))
        z=int(float(st[j]['station_height_masl'])-float(st[i]['station_height_masl']))
        rows.append(dict(first=i,second=j,horizontal_km=f'{km:.1f}',elevation_difference_m=z,source=CREDIT))
    return rows


def instant_check(date,hour,reference):
    values={}
    for r in read(SRC/'spot.csv'):
        dt=datetime.strptime(r['reference_timestamp'],FMT)
        k=dt,r['station_abbr']
        assert k not in values
        values[k]=tenth(r['tre200s0'])
    assert date==SPOT[-1].date() and hour==SPOT[-1].hour+1 and SPOT[-1].minute==0
    output=[]
    for ix,dt in enumerate(SPOT):
        x,y,z=[values.pop((dt,key)) for key in SITES]
        output.append(dict(utc=dt.isoformat(timespec='minutes')+'Z',time_cet=f'{dt.hour+1:02}:{dt.minute:02}',
            mag_c=decimal(x),otl_c=decimal(y),cim_c=decimal(z),cim_minus_mag_c=decimal(z-x),source=CREDIT))
    assert not values
    for site,n in zip(SITES,reference):
        assert round(sum(tenth(row[site.lower()+'_c']) for row in output)/6)==n
    return output


def order(gap):
    return 'cim' if gap>0 else 'mag' if gap<0 else 'tie'


def clock(rows):
    records=[]
    for h in HOURS:
        col=[day[h-1] for day in rows.values()]
        gaps=[z-x for x,y,z in col]
        peak=max(gaps)
        records.append(dict(end_hour_cet=h,dates=len(col),cim_warmer=sum(g>0 for g in gaps),
            tie=gaps.count(0),mag_warmer=sum(g<0 for g in gaps),
            cim_at_least_1c_warmer=sum(g>=10 for g in gaps),cim_at_least_3c_warmer=sum(g>=30 for g in gaps),
            cim_at_least_5c_warmer=sum(g>=50 for g in gaps),mag_below_zero_cim_above_zero=sum(x<0<z for x,y,z in col),
            mag_below_otl_below_cim=sum(x<y<z for x,y,z in col),
            median_cim_minus_mag_c=f'{median(gaps)/10:.2f}',maximum_cim_minus_mag_c=decimal(peak),
            dates_at_maximum=gaps.count(peak),source=CREDIT))
    return records


def compare(rows,a=8,b=15):
    gaps=[(r[a-1][2]-r[a-1][0],r[b-1][2]-r[b-1][0]) for r in rows.values()]
    counts=Counter((order(x),order(y)) for x,y in gaps)
    cells={i+'_then_'+j:counts[i,j] for i in ('cim','tie','mag') for j in ('cim','tie','mag')}
    assert sum(cells.values())==len(rows)
    return dict(first_hour_cet=a,second_hour_cet=b,dates=len(rows),
        cim_warmer_first=sum(x>0 for x,y in gaps),cim_warmer_second=sum(y>0 for x,y in gaps),
        **cells,source=CREDIT)


def runs(data,threshold=1):
    """Consecutive eligible hourly reports. Do not bridge months outside DJF."""
    out=[]
    last=None
    for d,day in data.items():
        for h,(x,y,z) in enumerate(day,1):
            timestamp=datetime.combine(d,datetime.min.time())+timedelta(hours=h)
            delta=z-x
            if delta<threshold:
                continue
            if last is None or timestamp-last!=timedelta(hours=1):
                out.append(dict(winter=season(d),lower_bound_c=decimal(threshold),hours=0,
                        first_end_cet=timestamp.isoformat(timespec='minutes')+'+01:00',
                        last_end_cet='',min_gap_c=decimal(delta),max_gap_c=decimal(delta),
                        first_max_end_cet=timestamp.isoformat(timespec='minutes')+'+01:00',source=CREDIT))
            row=out[-1]
            row['hours']+=1
            row['last_end_cet']=timestamp.isoformat(timespec='minutes')+'+01:00'
            if delta<tenth(row['min_gap_c']):
                row['min_gap_c']=decimal(delta)
            if delta>tenth(row['max_gap_c']):
                row['max_gap_c']=decimal(delta)
                row['first_max_end_cet']=row['last_end_cet']
            last=timestamp
    return sorted(out,key=lambda r:(-r['hours'],r['first_end_cet']))


def make():
    data=series()
    WEB.mkdir(exist_ok=True)
    DOC.mkdir(exist_ok=True)
    hours,days=[],[]
    for d,day in data.items():
        for h,(x,y,z) in enumerate(day,1):
            hours.append(dict(date_cet=d.isoformat(),winter=season(d),end_hour_cet=h,end_utc=f'{d}T{h-1:02}:00Z',
                mag_c=decimal(x),otl_c=decimal(y),cim_c=decimal(z),cim_minus_mag_c=decimal(z-x),warmer=order(z-x),source=CREDIT))
        row=dict(date_cet=d.isoformat(),winter=season(d))
        for h in (8,15):
            x,y,z=day[h-1]
            for key,val in zip(['mag','otl','cim','cim_minus_mag'],[x,y,z,z-x]):
                row[f'{key}_{h:02}_c']=decimal(val)
            row[f'warmer_{h:02}']=order(z-x)
        daily=[z-x for x,y,z in day]
        row.update(hours_cim_warmer=sum(g>0 for g in daily),max_cim_minus_mag_c=decimal(max(daily)),
                   first_hour_at_maximum=daily.index(max(daily))+1,source=CREDIT)
        days.append(row)
    extreme=max((z-x,d,h) for d,day in data.items() for h,(x,y,z) in enumerate(day,1))
    peak,d,h=extreme
    assert sum(z-x==peak for day in data.values() for x,y,z in day)==1
    spot=instant_check(d,h,data[d][h-1])
    write(WEB/'hours.csv',hours)
    write(WEB/'days.csv',days)
    write(WEB/'clock.csv',clock(data))
    write(WEB/'spot.csv',spot)
    write(WEB/'runs.csv',[r for k in [1,10,30,50] for r in runs(data,k)])
    write(DOC/'distances.csv',positions())
    write(DOC/'winters.csv',[dict(winter=s,**compare({d:v for d,v in data.items() if season(d)==s})) for s in WINTERS])
    write(DOC/'months.csv',[dict(month=m,**compare({d:v for d,v in data.items() if d.month==m})) for m in [12,1,2]])
    write(DOC/'pairs.csv',[compare(data,a,b) for a in HOURS for b in HOURS])
    return data


if __name__=='__main__':
    rows=make()
    print(compare(rows))
