"""Rebuild sht-data.json from the SHT GPX export.

Usage:  python build_data.py path/to/gpx_folder  [output.json]
The GPX folder needs: "SHT Main Trail.gpx", "SHT Spur Trails.gpx", "campsite.gpx".
Names come from arc_camps.json (2020 SHT_campsites layer) and th_names.json (trailheads from the Mapbox style),
both kept next to this script.
"""
import xml.etree.ElementTree as ET, math, json, heapq, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
T='{http://www.topografix.com/GPX/1/1}'; D=os.path.join(sys.argv[1] if len(sys.argv) > 1 else 'gpx', '')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'sht-data.json')
FT=5280
def hav(a,b):  # a,b = (lon,lat)
    R=3958.8; lo1,la1=map(math.radians,a); lo2,la2=map(math.radians,b)
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))
def tracks(f):
    out=[]
    for tr in ET.parse(D+f).getroot().findall(T+'trk'):
        pts=[(float(p.get('lon')),float(p.get('lat'))) for p in tr.iter(T+'trkpt')]
        ded=[p for i,p in enumerate(pts) if i==0 or p!=pts[i-1]]
        if len(ded)>1: out.append(ded)
    return out
def length(t): return sum(hav(t[i],t[i+1]) for i in range(len(t)-1))
def dp(pts,tol):  # Douglas-Peucker in degrees, iterative
    if len(pts)<3: return pts
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    cl=math.cos(math.radians(47))
    while st:
        a,b=st.pop(); ax,ay=pts[a][0]*cl,pts[a][1]; bx,by=pts[b][0]*cl,pts[b][1]
        dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy; best=-1; bi=-1
        for i in range(a+1,b):
            px,py=pts[i][0]*cl,pts[i][1]
            t=0 if L2==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L2))
            d=math.hypot(px-ax-t*dx,py-ay-t*dy)
            if d>best: best,bi=d,i
        if best>tol: keep[bi]=True; st+=[(a,bi),(bi,b)]
    return [p for p,k in zip(pts,keep) if k]
main=tracks('SHT Main Trail.gpx'); spurs=tracks('SHT Spur Trails.gpx')
# --- graph of main segments; nodes = clustered endpoints
nodes=[]
def node(p):
    for i,q in enumerate(nodes):
        if hav(p,q)*FT<30: return i
    nodes.append(p); return len(nodes)-1
edges=[]
for k,t in enumerate(main):
    a,b=node(t[0]),node(t[-1]); edges.append((a,b,length(t),k))
deg=[0]*len(nodes)
for a,b,_,_ in edges: deg[a]+=1; deg[b]+=1
dangling=[i for i,d in enumerate(deg) if d==1]
south=min(dangling,key=lambda i:nodes[i][1]); north=max(dangling,key=lambda i:nodes[i][1])
adj={i:[] for i in range(len(nodes))}
for a,b,l,k in edges: adj[a].append((b,l,k,False)); adj[b].append((a,l,k,True))
gaps=[]
for i in dangling:
    for j in dangling:
        if i<j and i not in (south,north) and j not in (south,north):
            d=hav(nodes[i],nodes[j])
            if d<1.0: adj[i].append((j,d,None,False)); adj[j].append((i,d,None,False)); gaps.append((nodes[i],nodes[j],round(d*FT)))
dist={south:0}; prev={}; pq=[(0,south)]
while pq:
    d,u=heapq.heappop(pq)
    if d>dist.get(u,1e9): continue
    for v,l,k,rev in adj[u]:
        nd=d+l
        if nd<dist.get(v,1e9): dist[v]=nd; prev[v]=(u,k,rev); heapq.heappush(pq,(nd,v))
path=[]; u=north
while u!=south:
    p,k,rev=prev[u]; path.append((p,u,k)); u=p
path.reverse()
line=[]; used=set()
for p,u,k in path:
    if k is None: continue
    used.add(k); t=main[k]
    if hav(t[0],nodes[p])>hav(t[-1],nodes[p]): t=t[::-1]
    line+= t if not line else t[1:] if hav(line[-1],t[0])*FT<30 else t
unused=[main[k] for k in range(len(main)) if k not in used]
print('main path miles %.1f, segments used %d, unused %d (%.1f mi), gaps bridged %s'%(length(line),len(used),len(unused),sum(map(length,unused)),gaps))
# --- simplify
TOL=2.5e-5
sline=dp(line,TOL)
print('line pts',len(line),'->',len(sline),'len %.2f'%length(sline))
cum=[0]
for i in range(len(sline)-1): cum.append(cum[-1]+hav(sline[i],sline[i+1]))
SCALE=length(line)/cum[-1]   # simplification shortens wiggles; keep the full-resolution mileage
cum=[c*SCALE for c in cum]
def snap(p):
    best=(1e9,0,0)
    cl=math.cos(math.radians(p[1]))
    for i in range(len(sline)-1):
        a,b=sline[i],sline[i+1]
        ax,ay=(a[0]-p[0])*cl,a[1]-p[1]; bx,by=(b[0]-p[0])*cl,b[1]-p[1]
        dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,-(ax*dx+ay*dy)/L2))
        d=math.hypot(ax+t*dx,ay+t*dy)
        if d<best[0]: best=(d,i,t)
    d,i,t=best; m=cum[i]+t*(cum[i+1]-cum[i])
    return m, d*69.0  # miles off trail approx
# --- campsites
arc=json.load(open(os.path.join(HERE, 'arc_camps.json')))
g=[(float(w.get('lon')),float(w.get('lat'))) for w in ET.parse(D+'campsite.gpx').getroot().findall(T+'wpt')]
pairs=sorted((hav(a[3:5],p),ai,gi) for ai,a in enumerate(arc) for gi,p in enumerate(g))
an={};gn={}
for d,ai,gi in pairs:
    if ai in an or gi in gn: continue
    if d*FT>2500: continue
    an[ai]=(gi,d); gn[gi]=(ai,d)
# leftovers: pair any unmatched name with an unmatched point within 3,000 ft (flagged to check)
for ai in range(len(arc)):
    if ai in an: continue
    cand=[(hav(arc[ai][3:5],g[gi]),gi) for gi in range(len(g)) if gi not in gn]
    if cand:
        d,gi=min(cand)
        if d*FT<3000: an[ai]=(gi,d); gn[gi]=(ai,d)
camps=[]
for gi,p in enumerate(g):
    m,off=snap(p)
    if gi in gn:
        ai,d=gn[gi]; a=arc[ai]
        camps.append({'name':a[0],'tents':a[1],'mile':round(m,1),'off':round(off,2),'check':d*FT>700,'match_ft':round(d*FT),'c':[round(p[0],5),round(p[1],5)]})
    else:
        camps.append({'name':None,'tents':None,'mile':round(m,1),'off':round(off,2),'check':True,'match_ft':None,'c':[round(p[0],5),round(p[1],5)]})
camps.sort(key=lambda c:c['mile'])
for i,c in enumerate(camps):
    c['prev']=round(c['mile']-camps[i-1]['mile'],1) if i>0 else None
    c['next']=round(camps[i+1]['mile']-c['mile'],1) if i<len(camps)-1 else None
print('campsites',len(camps),'unnamed',[c['c'] for c in camps if not c['name']],'checks',[(c['name'],c['match_ft']) for c in camps if c['check'] and c['name']])
print('unmatched arc names',[arc[i][0] for i in range(len(arc)) if i not in an])
# --- trailheads with miles (names from the user's Mapbox trailhead layer)
th=json.load(open(os.path.join(HERE, 'th_names.json')))
places=[]
for n,lon,lat in th:
    m,off=snap((lon,lat)); places.append({'name':n,'mile':round(m,2),'c':[lon,lat],'kind':'trailhead'})
# a few places the SHTA page names by a different label (locations from data in this project)
alias=[('Cramer Road', 'Lake Co Rd 7 Trailhead'),('Penn Blvd','Silver Bay Trailhead'),('Lake County Road 301 Fors Road','Lake Co 301 Trailhead'),('Northern Terminus','Otter Lake Rd Trailhead')]
byname={p['name']:p for p in places}
for a,t in alias: places.append({'name':a,'mile':byname[t]['mile'],'c':byname[t]['c'],'kind':'alias'})
places.append({'name':'Southern Terminus','mile':0,'c':[round(sline[0][0],5),round(sline[0][1],5)],'kind':'alias'})
# --- spurs simplified
sp=[dp(t,TOL) for t in spurs]+[dp(t,TOL) for t in unused]
r5=lambda t:[[round(x,5),round(y,5)] for x,y in t]
data={'meta':{'source':'SHT GPX export (Esri) + names from 2020 SHT_campsites and the map\'s trailhead layer','miles':round(cum[-1],1),'scale':round(SCALE,5),'built':__import__('datetime').date.today().isoformat()},
 'trail':r5(sline),'spurs':[r5(t) for t in sp],'campsites':camps,'places':places}
s=json.dumps(data,separators=(',',':'))
open(OUT,'w').write(s)
print('json KB',len(s)//1024,'spur pts',sum(map(len,sp)))
