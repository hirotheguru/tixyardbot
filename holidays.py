import datetime as dt, json
def easter(y):
    a,b,c=y%19,y//100,y%100
    h=(19*a+b-b//4-(b-(b+8)//25+1)//3+15)%30
    l=(32+2*(b%4)+2*(c//4)-h-c%4)%7
    m=(a+11*h+22*l)//451
    return dt.date(y,(h+l-7*m+114)//31,(h+l-7*m+114)%31+1)
FIXED=[("New Year",1,1),("Workers' Day",5,1),("Children's Day",5,27),("Democracy Day",6,12),
       ("Independence Day",10,1),("Christmas",12,25),("Boxing Day",12,26)]
def upcoming(today,days=7):
    found=[]
    for y in (today.year,today.year+1):
        found+=[(n,dt.date(y,m,d)) for n,m,d in FIXED]
        e=easter(y)
        found+=[("Good Friday",e-dt.timedelta(2)),("Easter",e),("Easter Monday",e+dt.timedelta(1))]
    for h in json.load(open("islamic.json")):
        if h["confirmed"]: found.append((h["name"],dt.date.fromisoformat(h["date"])))
    return [(n,d) for n,d in found if 0<=(d-today).days<=days]
