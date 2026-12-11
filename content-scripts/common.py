SOURCE = "https://mymahtas.moh.gov.my/index.php/docman-list/publications/cpg-list"

def q(stem, options, answer, explanation):
    return {"stem": stem, "options": options, "answer": "ABCDE".index(answer), "explanation": explanation}

def cpg(id, title, edition, year, specialty, fm_core, sections, mcqs):
    return {"id": id, "title": title, "edition": edition, "year": year, "specialty": specialty,
            "fmCore": fm_core, "sourceURL": SOURCE,
            "sections": [{"heading": h, "points": p} for h, p in sections],
            "mcqs": [dict(m, id=f"{id}-{i+1}") for i, m in enumerate(mcqs)]}

def stub(id, title, edition, year, specialty):
    return cpg(id, title, edition, year, specialty, False, [], [])
