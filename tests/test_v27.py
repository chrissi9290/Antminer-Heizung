import importlib.util, time
from datetime import datetime, timezone, timedelta
spec=importlib.util.spec_from_file_location("p","@@REPO@@/custom_components/s21_heizung/prognose.py"); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
# Sonnenstand Berlin 21.6. Mittag ≈ 61°, Süd
h,a=P.sonnenstand(datetime(2026,6,21,11,10,tzinfo=timezone.utc),52.5,13.4); assert 60<h<62 and abs(a)<3
h,a=P.sonnenstand(datetime(2026,6,21,4,0,tzinfo=timezone.utc),52.5,13.4); assert 5<h<12 and -125<a<-105
# Klarhimmel: Ost-Fläche morgens mehr als West-Fläche
assert P.poa_klar(h,a,30,-90) > P.poa_klar(h,a,30,90)
assert P.poa_klar(-5,0,30,0)==0
# Bewölkung senkt
assert P.poa_klar(50,0,30,0,100) < P.poa_klar(50,0,30,0,0)*0.4
# Leistung
assert abs(P.leistung_w(1000,10,0,14) - 10000*1.0*0.86*(1-0.004*(31.25-25)))<1
# Faktoren
lern={str(h):[[d,1000,800] for d in range(20)] for h in range(8,17)}
lern["8"]=[[d,1000,300] for d in range(20)]
f,g,n=P.faktoren(lern); assert n==20 and 0.7<g<0.8 and f[8]<0.45 and abs(f[12]-0.8)<0.05, (f,g)
f,g,n=P.faktoren({}); assert g==1.0 and n==0
# werte
p=P.Prognose(None)
jetzt=datetime.now().astimezone()
d0=jetzt.replace(hour=0,minute=0,second=0,microsecond=0)
for i in range(48):
    t=int((d0+timedelta(hours=i)).timestamp())
    p.roh[t]=1000.0 if 8<= (i%24) <=15 else 0.0
w=p.werte(jetzt)
assert w["heute"]==8.0 and w["morgen"]==8.0 and 0<=w["rest"]<=8, w
# messen: Stundenwechsel lernt
p2=P.Prognose(None); t0=int(time.time())//3600*3600
p2.roh[t0-3600]=1000.0
p2._stunde_t=t0-3600; p2._stunde_ist=700.0; p2._abdeckung=3500
p2.messen(500.0,100.0,True)
assert any(len(v)==1 and v[0][2]==700.0 for v in p2.lern.values()), p2.lern
print("v27 ok")
# 2.8: Kappung je Wechselrichter
k=P.kappen([({"wr":1},{0:4000,3600:6000}),({"wr":1},{0:3000,3600:3000}),({"wr":2},{0:5000,3600:5000})],{1:8000,2:4000})
assert k=={0:7000+4000,3600:8000+4000}, k
k=P.kappen([({"wr":1},{0:4000})],{}); assert k=={0:4000}
print("v28 ok")
