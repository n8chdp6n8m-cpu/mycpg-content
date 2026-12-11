SLIDES = [
 ("Management of\nHypertension", "Malaysian CPG · 5th Edition, 2018", []),
 ("Diagnosis", "Confirm before you label", [
   "Clinic BP ≥140/90 mmHg on 2 separate visits",
   "Home BP ≥135/85 mmHg confirms it"]),
 ("Drug treatment", "First-line choices", [
   "ACE inhibitor, ARB, calcium channel blocker or diuretic",
   "Beta-blockers are not first line",
   "Never combine an ACE inhibitor with an ARB"]),
 ("Targets", "Individualise", [
   "Most patients: below 140/90",
   "Diabetes or proteinuric CKD: about 130/80"]),
 ("Hypertensive urgency", "No acute organ damage", [
   "Lower BP gradually with oral drugs",
   "Avoid sublingual nifedipine"]),
]
SEGMENTS = [
 (0, -1, "Hypertension. Key points from the Malaysian Clinical Practice Guideline, fifth edition."),
 (1, 0, "Diagnose hypertension when the clinic blood pressure is one forty over ninety or higher, on two separate visits."),
 (1, 1, "Home readings of one thirty-five over eighty-five or higher confirm it."),
 (2, 0, "First-line drugs are ACE inhibitors, ARBs, calcium channel blockers, and diuretics."),
 (2, 1, "Beta-blockers are not first line."),
 (2, 2, "And never combine an ACE inhibitor with an ARB."),
 (3, 0, "For most patients, aim for a blood pressure below one forty over ninety."),
 (3, 1, "In diabetes, or proteinuric kidney disease, aim for around one thirty over eighty."),
 (4, 0, "Very high blood pressure without acute organ damage is hypertensive urgency. Lower it gradually, with oral agents."),
 (4, 1, "Avoid sublingual nifedipine, as a sudden fall can cause a stroke."),
]
# Words the text-to-speech engine mispronounces: correct British clinical pronunciation (IPA)
PRON = {
 "nifedipine": "naɪfˈɛdɪpiːn",
 "angiotensin": "ˌandʒɪəʊtˈɛnsɪn",
 "diuretics": "dˌaɪjʊɹˈɛtɪks",
 "ACE": "ˈeɪs",
 "ARBs": "ˌeɪ ɑː bˈiːz",
 "ARB": "ˌeɪ ɑː bˈiː",
 "spironolactone": "spˌaɪɹəʊnəlˈaktəʊn",
 "sublingual": "sʌblˈɪŋɡwəl",
 "proteinuric": "pɹˌəʊtiːnjˈʊəɹɪk",
}
