import sys, pickle
from pathlib import Path
sys.path.insert(0,'backend')
from collections import Counter
from ml.data import registry
from app.services.classifier import ScamModel, artifact_paths
from app.services.analyzer import analyze
m=ScamModel(*artifact_paths("2.3.0",Path("models")))
rows=[]
for s in ["reported_sms","reported_email","uci_sms_spam","synthetic_in","ushaar_ai_written"]:
    for r in registry.load(s):
        if r["split"]!="val": continue
        a=analyze(r["text"][:2000],None,{},m)
        rows.append(dict(set=s,y=r["label_binary"],text=r["text"],score=a["score"],p=a["scam_probability"],lang=a["language"],
          v="Uncertain" if a["status"]!="decided" else a["verdict"],flags=[f["id"] for f in a["flags"] if f["hit"]],idents=[i["kind"] for i in a["identifiers"]]))
pickle.dump(rows,open('./val.pkl','wb'))
for s in dict.fromkeys(r["set"] for r in rows):
    for y in (1,0):
        R=[r for r in rows if r["set"]==s and r["y"]==y]
        fl=[r for r in R if r["v"] in("Scam","Suspicious")]
        nf=[r for r in fl if not r["flags"]]
        print(f'{s:18} {"scam" if y else "normal":6} n={len(R)} Scam={sum(r["v"]=="Scam" for r in R)} Susp={sum(r["v"]=="Suspicious" for r in R)} | no-flag: Scam={sum(r["v"]=="Scam" for r in nf)} Susp={sum(r["v"]=="Suspicious" for r in nf)} | no-flag,no-ident flagged={sum(not r["idents"] for r in nf)}')
print("\nALL flagged normal messages")
for r in rows:
    if not r["y"] and r["v"] in("Scam","Suspicious"): print(r["set"][:8],r["v"],r["score"],r["flags"],r["idents"],"|",r["text"][:230].replace("\n"," "))
