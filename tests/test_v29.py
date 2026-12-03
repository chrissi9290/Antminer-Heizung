import ast
from typing import Any
src=open('@@REPO@@/custom_components/s21_heizung/__init__.py').read()
fn=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=="ausstattung"][0]
ns={"Any":Any,"KESSEL_ARTEN":("keiner","oel","gas","wp","pellets","fernwaerme")}; exec(ast.get_source_segment(src,fn),ns); A=ns["ausstattung"]
basis={"kessel":"oel","oel_aktiv":1,"ww_aktiv":0,"speicher_prio":0}
# alt: Fläche1 Ost WR1, Fläche2 West WR1, Fläche3 Süd WR2
g={"pv_kwp":6,"pv_neigung":35,"pv_ausrichtung":-90,"pv1_wr":1,"pv2_kwp":6,"pv2_neigung":35,"pv2_ausrichtung":90,"pv2_wr":1,"pv3_kwp":4,"pv3_neigung":20,"pv3_ausrichtung":0,"pv3_wr":2,"pv4_kwp":0,"wr2_max_kw":3.6}
s=A({**basis,**g},g,{})
assert s["pv_anlagen"]==2 and s["a1_richtungen"]==2 and s["a1_ausrichtung1"]==-90 and s["a1_ausrichtung2"]==90 and s["a2_richtungen"]==1 and s["a2_kwp1"]==4 and s["a2_wr_max_kw"]==3.6, s
s=A({**basis,"pv_anlagen":3},{"pv_anlagen":3,"pv_kwp":5},{}); assert s["pv_anlagen"]==3
print("v29 ok")
