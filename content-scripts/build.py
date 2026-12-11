import json, sys, datetime, argparse
import c_cardio, c_endo, c_resp_inf, c_psych_rheum, c_other, c_catalogue, r_part1, r_part2
RATIONALES = {**r_part1.R, **r_part2.R}
SPECIALTIES = [
 ("cardio","Cardiovascular","heart.fill"),("endo","Endocrine & Metabolic","drop.fill"),
 ("resp","Respiratory","lungs.fill"),("infect","Infectious Diseases","cross.case.fill"),
 ("psych","Psychiatry & Mental Health","brain.head.profile"),("neuro","Neurology","brain"),
 ("renal","Nephrology","flask.fill"),("rheum","Rheumatology & Musculoskeletal","figure.walk"),
 ("womens","Women's Health & Pregnancy","person.2.fill"),("paeds","Paediatrics & Child Health","figure.and.child.holdinghands"),
 ("cancer","Cancer","staroflife.fill"),("lifestyle","Lifestyle & Prevention","leaf.fill"),
 ("haem","Haematology","drop.circle.fill"),("eye","Ophthalmology","eye.fill"),("dental","Dental & Oral Health","mouth.fill"),
]
cpgs = []
for m in (c_cardio, c_endo, c_resp_inf, c_psych_rheum, c_other, c_catalogue): cpgs += m.CPGS
spec_ids = {s[0] for s in SPECIALTIES}
ids=set(); qids=set(); nq=0
for c in cpgs:
    assert c["id"] not in ids, c["id"]; ids.add(c["id"])
    assert c["specialty"] in spec_ids, c
    for m in c["mcqs"]:
        assert 4 <= len(m["options"]) <= 5, m["id"]
        assert 0 <= m["answer"] < len(m["options"]), m["id"]
        assert len(set(m["options"])) == len(m["options"]), m["id"]
        assert m["id"] not in qids; qids.add(m["id"]); nq+=1
        assert m["id"] in RATIONALES, "missing rationale: " + m["id"]
        sec, why = RATIONALES[m["id"]]
        assert sec in [x["heading"] for x in c["sections"]], (m["id"], sec)
        wrong = {"ABCDE"[i] for i in range(len(m["options"])) if i != m["answer"]}
        assert set(why) == wrong, (m["id"], sorted(why), sorted(wrong))
        m["section"] = sec
        m["why"] = ["" if i == m["answer"] else why["ABCDE"[i]] for i in range(len(m["options"]))]
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--rev", type=int, default=0)
args = ap.parse_args()
today = datetime.date.today()
lib = {"contentVersion": int(today.strftime("%Y%m%d")) * 100 + args.rev,
       "version": "1.0", "generated": today.isoformat(),
       "specialties": [{"id":a,"name":b,"icon":c} for a,b,c in SPECIALTIES], "cpgs": cpgs}
json.dump(lib, open(args.out,"w"), ensure_ascii=False, indent=1)
print(len(cpgs),"CPGs,", sum(1 for c in cpgs if c["sections"]),"with summaries,", nq,"MCQs")
