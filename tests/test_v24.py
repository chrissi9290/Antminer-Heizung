src=open('test_ctrl.py').read()
exec(src.split('print("=== Entscheidung ===")')[0])
import importlib, sys
E=importlib.import_module("s21c.ersatz")
def d(**k):
    i=dict(base); i.update(k); return C.decide(i,True,False)
r=d(modus="Nur Wärme"); assert r["watt"]==3000, r
# Drossel: Wasser 63 zwischen 60 und 66 -> halbe Strecke 3000->1000 = 2000
r=d(modus="Nur Wärme",drossel=True,drossel_temp=63,drossel_ab=60,drossel_bis=66); assert r["watt"]==2000 and "gedrosselt" in r["grund"], r
r=d(modus="Nur Wärme",drossel=True,drossel_temp=67,drossel_ab=60,drossel_bis=66); assert r["watt"]==1000, r
r=d(modus="Nur Wärme",drossel=True,drossel_temp=55,drossel_ab=60,drossel_bis=66); assert r["watt"]==3000, r
# §14a
r=d(modus="Nur Wärme",p14a_w=2500); assert r["watt"]==2500 and "§14a" in r["grund"], r
r=d(modus="Nur Wärme",p14a_w=500); assert r["watt"]==0 and "§14a" in r["grund"], r
# ohne Puffer
r=d(modus="Nur Wärme",ohne_puffer=True,hk_pumpe=False); assert r["watt"]==0 and "Heizkreispumpe" in r["grund"], r
r=d(modus="Nur Wärme",ohne_puffer=True,hk_pumpe=True); assert r["watt"]==3000, r
r=d(modus="Nur Wärme",ohne_puffer=True,hk_pumpe=None); assert r["watt"]==3000, r
# Ersatz-Preise
p,n=E.waerme_preis({"kessel":"wp","wp_strompreis":0.28,"wp_jaz":3.5}); assert abs(p-0.08)<1e-9 and n=="Wärmepumpe"
p,n=E.waerme_preis({"kessel":"pellets","pelletpreis":0.36,"pellet_kwh_kg":4.8,"pellet_wirkungsgrad":90}); assert abs(p-0.36/4.32)<1e-9
p,n=E.waerme_preis({"kessel":"fernwaerme","fw_preis":0.14}); assert p==0.14 and n=="Fernwärme"
p,n=E.waerme_preis({"kessel":"keiner","kamin_aktiv":1,"holzpreis_rm":80,"holz_kwh_rm":2100,"kamin_wirkungsgrad":75}); assert n=="Holz"
p,n=E.waerme_preis({"kessel":"oel","oelpreis":1.0,"oel_kwh_liter":10,"kesselwirkungsgrad":100}); assert abs(p-0.1)<1e-9
assert abs(E.kessel_kw({"kessel":"oel","oel_duese_lh":2,"oel_kwh_liter":10,"kesselwirkungsgrad":85})-17)<1e-9
print("v24 ok")
