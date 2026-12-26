import os,re,sys,json,time,html,datetime as dt
import requests
import design,holidays
SITE="https://tix-yard.com.ng"; STATE="posted-events.json"; API="https://graph.instagram.com"
NOW=dt.datetime.utcnow()+dt.timedelta(hours=1)  # Nigeria time

MANUAL=os.environ.get("GITHUB_EVENT_NAME")=="workflow_dispatch"
def load(): return json.load(open(STATE)) if os.path.exists(STATE) else {}
def save(s): json.dump(s,open(STATE,"w"),indent=2)
def get(url):
    r=requests.get(url,timeout=30); r.raise_for_status(); r.encoding="utf-8"; return r.text
def meta(page,key):
    for tag in re.findall(r"<meta[^>]+>",page):
        if f'"{key}"' in tag:
            m=re.search(r'content="([^"]*)"',tag)
            if m: return html.unescape(m.group(1))
    return ""
def when(text):
    d=dt.datetime.strptime(f"{text.split(', ',1)[1]} {NOW.year}","%d %b, %H:%M %Y") if text.count(",")>1 else None
    if d and d<NOW-dt.timedelta(days=180): d=d.replace(year=d.year+1)
    return d
def events():
    pages=get(SITE+"/")+get(SITE+"/events")
    for slug in dict.fromkeys(re.findall(r'/e/([a-z0-9-]+)',pages)):
        p=get(f"{SITE}/e/{slug}")
        parts=meta(p,"og:description").split(" · ")
        if len(parts)<3: continue
        try: d=when(parts[0])
        except Exception: d=None
        if not d: print("Skipped, date not understood:",slug); continue
        if d<=NOW: continue
        yield dict(slug=slug,title=meta(p,"og:title"),date=parts[0],starts=d.isoformat(),
                   venue=parts[1],price=parts[2],adult="18+" in meta(p,"og:description"))

def flyer(e,path):
    price=e["price"]+(" · 18+ only" if e["adult"] else "")
    design.draw(path,e["title"],[e["date"],e["venue"],price],f"tix-yard.com.ng/e/{e['slug']}",e["slug"])

def make_holidays(s):
    for name,day in holidays.upcoming(NOW.date()):
        slug=f"holiday-{re.sub('[^a-z]+','-',name.lower())}-{day.year}"
        if slug in s: continue
        os.makedirs("flyers",exist_ok=True); os.makedirs("drafts",exist_ok=True)
        hello="Happy "+name if name!="Good Friday" else "Blessed Good Friday"
        design.draw(f"flyers/{slug}.jpg",hello,[day.strftime("%d %B %Y"),"From all of us at Tixyard"],"tix-yard.com.ng",slug)
        open(f"drafts/{slug}.txt","w",encoding="utf-8").write(f"{hello} from Tixyard! 🎉\n\n#Tixyard #Nigeria")
        s[slug]={"title":name,"starts":f"{day}T23:59","published":False,"kind":"holiday"}
        save(s); print("Drafted",slug)

def make():
    s=load(); make_holidays(s)
    if NOW.weekday()!=0 and not MANUAL: return  # events: Mondays only
    for e in sorted(events(),key=lambda e:e["starts"]):
        if e["slug"] in s: continue
        os.makedirs("flyers",exist_ok=True); os.makedirs("drafts",exist_ok=True)
        flyer(e,f"flyers/{e['slug']}.jpg")
        cap=(f"{e['title']} 🔥\n\n📅 {e['date']}\n📍 {e['venue']}\n🎟 {e['price']}"
             +(" (18+ only)" if e["adult"] else "")
             +f"\n\nTickets: tix-yard.com.ng/e/{e['slug']}\nTag who you're going with 👇\n\n#Tixyard #EventsInNigeria #NaijaEvents #NaijaNightlife")
        open(f"drafts/{e['slug']}.txt","w",encoding="utf-8").write(cap)
        s[e["slug"]]={"title":e["title"],"starts":e["starts"],"published":False}
        save(s); print("Drafted",e["slug"]); return
    print("No new event")

def publish():
    token,user,repo=os.environ["IG_TOKEN"],os.environ["IG_USER_ID"],os.environ["GITHUB_REPOSITORY"]
    s=load(); auth={"Authorization":"Bearer "+token}
    def call(method,path,**kw):
        r=requests.request(method,f"{API}/{path}",headers=auth,timeout=60,**kw)
        if not r.ok: sys.exit("Instagram error: "+r.text)
        return r.json()
    done_event=False
    for slug,e in s.items():
        starts=dt.datetime.fromisoformat(e["starts"])
        if e["published"] or starts<=NOW: continue
        holiday=e.get("kind")=="holiday"
        if holiday and starts.date()!=NOW.date(): continue
        if not holiday and (done_event or (NOW.weekday()!=0 and not MANUAL)): continue
        img=f"https://raw.githubusercontent.com/{repo}/main/flyers/{slug}.jpg"
        cap=open(f"drafts/{slug}.txt",encoding="utf-8").read()
        box=call("POST",f"{user}/media",data={"image_url":img,"caption":cap})["id"]
        for _ in range(20):
            if call("GET",f"{box}?fields=status_code").get("status_code")=="FINISHED": break
            time.sleep(5)
        call("POST",f"{user}/media_publish",data={"creation_id":box})
        e["published"]=True; save(s); print("Published",slug)
        done_event=done_event or not holiday

{"make":make,"publish":publish}[sys.argv[1]]()
