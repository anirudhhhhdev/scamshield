import pickle,re,sys
rows=pickle.load(open('./val.pkl','rb'))
# places you go to yourself: a stranger gains nothing from them
OFFLINE=re.compile(r"\b(?:visit|at|to|from|contact|in)\s+(?:(?:your|the|any|our|a|nearest|home|base|local|parent|bank|college|customer|care|service|accounts?|placement|post)\s+)*(?:branch|office|cent(?:re|er)|counter|cell)\b",re.I)
HOOK=re.compile(r"""https?|www\.|\d{5,}|\blinks?\b|\bclick|\btap\b|\bhere\b|\bonline\b|\bwebsite\b|\b(?:log|sign)[ -]?(?:in|on)\b
|\bre?ply\b|\btext\b|\btxt\b|\bmsg\b|\bmessage\b|\bsms\b|\bwhat'?s\s?app\b|\btelegram\b|\bcontact\b|\bdial\b|\brespond\b
|\bcall(?:ing)?\s+(?:us|me|now|on|at|the|this|our|back|to|immediately|\+?\d)|\b(?:please|to|pls|or)\s+call\b|\bcall\W*$|\be-?mail\b|\bvisit\b|\bdownload|\binstall|\bregister\b|\bapply\b|\bclaim|\bredeem|\bgrab\b
|\bverify|\bvalidate|\bconfirm\b|\bupdate\b(?!\s+(?:is|was|has))|\bactivate\b|\bre-?activate\b|\bunlock\b|\brestore\b|\bpay\b|\bpaid\b|\bpaying\b|\bpayment\b|\bsettle\b|\bdeposit\b|\bsend\b|\btransfer\b|\bshare\b|\bprovide\b|\benter\b|\bfill\b|\bsubmit\b|\bfollow\b|\bcheck\b|\bview\b|\bcancel\b|\bstop\b|\bvia\b|\bmodify\b|\bschedule\b|\bhandle\b|\bneed\b|\bhelp\b|\bclear\b|\binvest|\bearn|\bjoin\s+(?:us|our|now)|\brefund\b|\bfee\b
|\bkarein\b|\bkaro\b|\bkare\b|\bkijiye\b|\bbatayein\b|\bbata\b|\bbhej|\bdaalo\b|\bpannunga\b|\bpannu|\bpodi\b|\bcheyandi\b|\bcheyyandi\b|\bpampandi\b|\bcooperate\b|[:>]\s*$""",re.I|re.X)
def gate(r,weak):
    if r["lang"] or r["idents"] or r["v"] not in("Scam","Suspicious"): return False
    if set(r["flags"])-weak: return False
    return not HOOK.search(OFFLINE.sub(" ",r["text"]))
if __name__=="__main__":
    for name,weak in (("A no flags",set()),("B also urgency alone",{"urgency"})):
        print("==",name)
        for s in dict.fromkeys(r["set"] for r in rows):
            for y in (1,0):
                R=[r for r in rows if r["set"]==s and r["y"]==y]; fl=sum(r["v"] in("Scam","Suspicious") for r in R); g=[r for r in R if gate(r,weak)]
                print(f'{s:18}{"scam" if y else "normal":7}{fl}/{len(R)} {fl/len(R):.1%} -> {(fl-len(g))/len(R):.1%} ({len(g)} moved)')
                if name[0]=="B":
                    for r in g[:30]: print("      ",r["score"],r["text"][:150].replace("\n"," "))
