# Per-question rationales: question id -> (summary section it tests, {wrong option letter: why it is wrong})
R = {
"htn-1": ("Diagnosis", {
  "A": "Stage 1 needs raised BP outside the clinic too; home BP here is normal (below 135/85).",
  "C": "Masked hypertension is the reverse: normal clinic BP but raised home or ambulatory BP.",
  "D": "Isolated systolic hypertension means SBP ≥140 with DBP <90; his DBP is also raised in clinic, and home BP is normal.",
  "E": "Stage 2 starts at 160/100 mmHg, and home readings are normal anyway."}),
"htn-2": ("Drug treatment", {
  "A": "ACE inhibitors are a first-line class.",
  "B": "ARBs are a first-line class, especially if ACE inhibitors cause cough.",
  "C": "Dihydropyridine CCBs such as amlodipine are first-line.",
  "D": "Thiazide-like diuretics such as indapamide are first-line."}),
"htn-3": ("Drug treatment", {
  "A": "Amlodipine lowers BP but does not reduce albuminuria; ACEi/ARB are preferred here.",
  "C": "Beta-blockers are not first-line and have no renal protective benefit.",
  "D": "A thiazide is reasonable as add-on, but ACEi/ARB are preferred with albuminuria.",
  "E": "Alpha-blockers are not first-line antihypertensives."}),
"htn-4": ("Hypertensive crisis", {
  "A": "Sublingual nifedipine causes abrupt, unpredictable falls in BP and can cause stroke or MI.",
  "B": "IV therapy in ICU is for hypertensive emergency, which needs acute target organ damage.",
  "D": "BP of 190/120 needs treatment now; waiting 3 months is unsafe.",
  "E": "IV GTN is used for emergencies such as acute pulmonary oedema or ACS, not asymptomatic urgency."}),
"htn-5": ("Drug treatment", {
  "A": "Two drugs at any dose is not enough; doses must be optimal and include a diuretic.",
  "C": "The definition requires a diuretic, not a beta-blocker.",
  "D": "Spironolactone is the usual fourth drug used to treat resistant hypertension, not part of its definition.",
  "E": "Lifestyle failure alone just means drug treatment is needed."}),
"htn-6": ("Drug treatment", {
  "A": "ACEi + CCB is a recommended combination, often as a single pill.",
  "B": "ACEi + thiazide is a recommended combination.",
  "D": "ARB + CCB is a recommended combination.",
  "E": "CCB + thiazide is acceptable, for example in older patients."}),
"cvdprev-1": ("Risk assessment", {
  "A": "QRISK3 is derived from UK data and is not the score recommended in the Malaysian CPG.",
  "B": "SCORE2 is calibrated for European populations.",
  "D": "Pooled Cohort Equations are US-derived and not the Malaysian recommendation.",
  "E": "WHO/ISH charts are an option where tests are limited, but the CPG recommends Framingham."}),
"cvdprev-2": ("Drug therapy", {
  "A": "At 8% risk the bleeding risk from aspirin outweighs the small benefit in primary prevention.",
  "B": "300 mg is a loading dose for acute events, never for primary prevention.",
  "D": "Clopidogrel has no role in primary prevention.",
  "E": "LDL-C level is managed with statins, not aspirin."}),
"cvdprev-3": ("Risk assessment", {
  "A": "Low risk is <10%.",
  "C": "High risk is >20%.",
  "D": "Very high risk applies to established CVD or equivalent, not a calculated 15%.",
  "E": "It can be classified: 10–20% is intermediate."}),
"lipid-1": ("Risk categories and LDL-C targets", {
  "A": "After MI he is very high risk; target is ≤1.8 mmol/L, so 2.4 is not at target.",
  "C": "Fibrates mainly lower triglycerides and do not replace statins for LDL-C lowering.",
  "D": "Omega-3 does not lower LDL-C meaningfully.",
  "E": "Ezetimibe is an add-on to a statin, not a replacement, unless the statin is not tolerated."}),
"lipid-2": ("Risk categories and LDL-C targets", {
  "A": "≤1.4 is not the Malaysian 2017 target for this group.",
  "B": "≤1.8 is for very high risk, such as diabetes with target organ damage or established CVD.",
  "D": "≤3.4 is too lenient for diabetes.",
  "E": "≤4.1 is far above any recommended target."}),
"lipid-3": ("Triglycerides", {
  "A": "Hyperthyroidism tends to lower cholesterol and causes weight loss.",
  "C": "Addison's disease causes weight loss and is not a typical cause of dyslipidaemia.",
  "D": "Iron deficiency does not cause dyslipidaemia.",
  "E": "Vitamin D deficiency is not a recognised secondary cause of dyslipidaemia."}),
"lipid-4": ("Treatment", {
  "A": "Routine CK monitoring is not recommended in asymptomatic patients.",
  "C": "Muscle biopsy is not a first step; check CK first.",
  "D": "Liver biopsy has no role in statin muscle symptoms.",
  "E": "Most patients can continue a statin, perhaps at a lower dose or a different agent, after assessment."}),
"hf-1": ("HFrEF treatment", {
  "A": "Bisoprolol is an evidence-based beta-blocker that reduces mortality.",
  "B": "Spironolactone (MRA) reduces mortality in HFrEF.",
  "C": "ACE inhibitors such as enalapril reduce mortality.",
  "E": "Sacubitril/valsartan reduces mortality compared with enalapril."}),
"hf-2": ("Drugs to avoid", {
  "A": "Bisoprolol is recommended in HFrEF and helps rate control in AF.",
  "C": "Digoxin is acceptable for rate control in HFrEF.",
  "D": "Amlodipine is neutral in HFrEF and can be used for BP.",
  "E": "Perindopril is a prognostic drug in HFrEF and treats hypertension."}),
"hf-3": ("Self-care", {
  "A": "0.5 kg a week is within normal variation.",
  "C": "Waiting for 5 kg in a month is too late; decompensation is often already established.",
  "D": "10% in a year is a slow trend, not an acute warning sign.",
  "E": "Small day-to-day fluctuations are normal; the threshold is about 2 kg in 3 days."}),
"hf-4": ("Classification", {
  "A": "HFrEF is LVEF <40%.",
  "C": "HFpEF is LVEF ≥50%.",
  "D": "A reduced EF of 45% with symptoms is not normal.",
  "E": "Restrictive cardiomyopathy is a specific diagnosis, not an EF category."}),
"scad-1": ("Management", {
  "A": "One dose is not enough; give up to 3 doses 5 minutes apart before calling for help.",
  "C": "Waiting for 6 doses delays treatment of a possible ACS.",
  "D": "Rest alone for 30 minutes delays care; persistent pain needs GTN then emergency help.",
  "E": "Persistent angina may be ACS and does need an ambulance."}),
"scad-2": ("Management", {
  "A": "Ivabradine is a second-line option.",
  "B": "Nicorandil is a second-line option.",
  "D": "Ranolazine is a second-line option.",
  "E": "Long-acting nitrates are second-line."}),
"stroke-1": ("Acute treatment", {
  "A": "1.5 hours is not the cut-off; earlier treatment is better but the window is 4.5 hours.",
  "B": "3 hours was the older window; it has been extended to 4.5 hours for eligible patients.",
  "D": "12 hours is beyond the IV thrombolysis window (selected thrombectomy cases can be later).",
  "E": "24 hours applies only to selected thrombectomy candidates, not IV thrombolysis."}),
"stroke-2": ("TIA and minor stroke", {
  "A": "A high-risk TIA needs antiplatelet therapy urgently.",
  "C": "Warfarin is for cardioembolic causes such as AF, not a TIA in sinus rhythm.",
  "D": "Long-term DAPT increases bleeding without extra benefit; it is limited to about 21 days.",
  "E": "Ticagrelor + aspirin for 12 months is an ACS regimen, not standard after TIA."}),
"stroke-3": ("Secondary prevention", {
  "A": "Aspirin is much less effective than anticoagulation for AF-related stroke.",
  "B": "Clopidogrel does not prevent cardioembolic stroke adequately.",
  "D": "DAPT is inferior to anticoagulation in AF and still causes bleeding.",
  "E": "Leaving AF untreated after stroke carries a high recurrence risk."}),
"af-1": ("Stroke prevention", {
  "A": "Female sex alone scores 1, but she also scores for age and hypertension.",
  "B": "This misses one item: age 65–74, female sex and hypertension each score 1.",
  "D": "4 would need another factor, such as age ≥75 (2 points) or diabetes.",
  "E": "5 is too high for her risk factors."}),
"af-2": ("Stroke prevention", {
  "A": "INR below 2 gives inadequate stroke protection.",
  "C": "2.5–3.5 is for some mechanical valves, not non-valvular AF.",
  "D": "3.0–4.0 increases bleeding risk.",
  "E": "INR above 4 is dangerous."}),
"af-3": ("Stroke prevention", {
  "A": "A high HAS-BLED score is not a reason to withhold anticoagulation.",
  "B": "Aspirin is ineffective for stroke prevention in AF and still causes bleeding.",
  "D": "Clopidogrel alone is not effective stroke prevention in AF.",
  "E": "Delaying leaves him exposed to stroke; fix bleeding risks while anticoagulating."}),
"t2dm-1": ("Diagnostic criteria (venous plasma)", {
  "A": "5.7% is the lower limit of prediabetes.",
  "B": "6.0% falls in the prediabetes range (5.7–6.2%).",
  "D": "6.5% is used internationally, but Malaysia uses 6.3%.",
  "E": "7.0% is a common treatment target, not the diagnostic cut-off."}),
"t2dm-2": ("Diagnostic criteria (venous plasma)", {
  "A": "Normal fasting glucose is below 6.1 mmol/L.",
  "C": "IGT is defined by the 2-hour OGTT value (7.8–11.0), not fasting glucose.",
  "D": "Diabetes needs FPG ≥7.0 mmol/L.",
  "E": "She is not pregnant."}),
"t2dm-3": ("Pharmacotherapy", {
  "A": "Diet alone is inadequate with HbA1c 11.5% and catabolic symptoms.",
  "B": "Metformin alone is unlikely to control such high glucose with symptoms.",
  "D": "Acarbose is a weak agent and unsuitable here.",
  "E": "Delaying treatment with this degree of hyperglycaemia is unsafe."}),
"t2dm-4": ("Pharmacotherapy", {
  "A": "At eGFR <60 metformin can continue with monitoring.",
  "B": "At eGFR 30–45 the dose is reduced, not stopped.",
  "D": "Waiting until eGFR <15 is too late; stop below 30.",
  "E": "It must be stopped in severe renal impairment because of lactic acidosis risk."}),
"t2dm-5": ("Pharmacotherapy", {
  "A": "Thiazolidinediones cause fluid retention and worsen heart failure.",
  "C": "Sulphonylureas have no heart failure benefit and cause hypoglycaemia.",
  "D": "Saxagliptin increased heart failure hospitalisation in trials.",
  "E": "Alpha-glucosidase inhibitors have no heart failure benefit."}),
"t2dm-6": ("Complication screening", {
  "A": "Monthly checks are unnecessary.",
  "B": "Six-monthly screening is not routine unless retinopathy is present.",
  "D": "Five-yearly is too infrequent.",
  "E": "Waiting for symptoms misses treatable retinopathy."}),
"t2dm-7": ("Hypoglycaemia and Ramadan", {
  "A": "IM glucagon is for patients who cannot swallow safely.",
  "C": "IV dextrose is for unconscious patients or those unable to take oral glucose.",
  "D": "Complex carbohydrate is too slow; give fast-acting glucose first, then a longer-acting snack.",
  "E": "Sulphonylurea hypoglycaemia can recur; he needs treatment, observation and medication review."}),
"dip-1": ("Diagnostic criteria (75 g OGTT)", {
  "A": "FPG 4.9 (<5.1) and 2-hour 7.5 (<7.8) are both normal.",
  "C": "Both values are normal.",
  "D": "FPG 5.0 is just below 5.1 and 2-hour 7.6 is below 7.8, so neither criterion is met.",
  "E": "Both values are just below the cut-offs."}),
"dip-2": ("Postpartum", {
  "A": "Testing before discharge is too early; glucose may still be settling.",
  "C": "Six months is later than recommended.",
  "D": "She needs testing now because of her high future risk of T2DM.",
  "E": "Diet-controlled GDM still carries a high risk of later T2DM."}),
"dip-3": ("Management", {
  "A": "Perindopril is teratogenic, and women with diabetes need 5 mg folic acid.",
  "C": "Metformin is safe to continue in pregnancy planning.",
  "D": "Statins should be stopped before conception.",
  "E": "Poor control at conception increases miscarriage and malformation risk."}),
"dip-4": ("Glycaemic targets in pregnancy", {
  "A": "≤6.7 is the 2-hour post-meal target.",
  "C": "≤8.5 is a non-pregnant post-meal target.",
  "D": "≤10.0 is too high in pregnancy.",
  "E": "11.1 is a diagnostic threshold for diabetes, not a target."}),
"obesity-1": ("Definitions (Asian cut-offs)", {
  "A": "Normal is 18.5–22.9.",
  "B": "Overweight is 23.0–27.4.",
  "D": "28 is not morbid obesity.",
  "E": "'Pre-obese' is not the Malaysian category used; 28 is obese."}),
"obesity-2": ("Definitions (Asian cut-offs)", {
  "A": "70 cm is below the cut-off.",
  "C": "88 cm is a Western cut-off for women.",
  "D": "94 cm is a European cut-off for men.",
  "E": "102 cm is a Western cut-off for men."}),
"obesity-3": ("Management", {
  "A": "1–2% a year is too little to give meaningful health benefit.",
  "C": "20% in 3 months is unrealistic and unsafe without surgery.",
  "D": "Reaching normal BMI quickly is unrealistic and not necessary for benefit.",
  "E": "30% a year is usually only achievable with bariatric surgery."}),
"thyroid-1": ("Hyperthyroidism", {
  "A": "Continuing carbimazole risks fatal agranulocytosis.",
  "C": "Increasing the dose worsens the risk.",
  "D": "TSH does not assess neutrophils; an FBC is needed.",
  "E": "Levothyroxine is for hypothyroidism."}),
"thyroid-2": ("Hyperthyroidism", {
  "A": "Carbimazole carries a risk of embryopathy in the first trimester.",
  "B": "Methimazole carries the same first-trimester risk as carbimazole.",
  "D": "Radioactive iodine is contraindicated in pregnancy.",
  "E": "Lugol's iodine is only used short term before surgery."}),
"thyroid-3": ("Hypothyroidism", {
  "A": "Treatment is usually reserved for TSH >10, pregnancy or planned pregnancy.",
  "C": "Carbimazole treats hyperthyroidism.",
  "D": "Ultrasound and FNAC are for thyroid nodules.",
  "E": "Radioactive iodine treats hyperthyroidism."}),
"thyroid-4": ("Hypothyroidism", {
  "A": "One week is too soon for TSH to reach a new steady state.",
  "B": "Two weeks is too soon.",
  "D": "Six months is unnecessarily long after a dose change.",
  "E": "Twelve months is too long after a change."}),
"asthma-1": ("Treatment principles", {
  "A": "SABA-only treatment increases the risk of severe attacks and death.",
  "C": "Montelukast alone is less effective than ICS.",
  "D": "LABA without ICS is dangerous in asthma.",
  "E": "Theophylline is not first-line and has a narrow therapeutic range."}),
"asthma-2": ("Diagnosis", {
  "A": "A normal ratio with no reversibility does not support asthma.",
  "C": "This suggests a restrictive pattern.",
  "D": "Reduced DLCO suggests parenchymal or vascular disease, not asthma.",
  "E": "A 5% change is below the significant threshold."}),
"asthma-3": ("Acute exacerbation", {
  "A": "RR 26 is not severe (severe is >30).",
  "B": "Speaking in sentences suggests a mild to moderate attack.",
  "D": "PEF 70% suggests a mild to moderate attack.",
  "E": "HR 105 is below the severe threshold of 120."}),
"asthma-4": ("Treatment principles", {
  "A": "Stopping ICS completely risks exacerbations.",
  "C": "Adding drugs is not needed when asthma is controlled.",
  "D": "Stepping up is for poor control.",
  "E": "Oral steroids are for exacerbations or severe asthma."}),
"copd-1": ("Diagnosis", {
  "A": "Diagnosis uses the post-bronchodilator ratio, and 0.75 is above 0.70.",
  "C": "A normal FEV1 does not show airflow limitation.",
  "D": "This is a restrictive pattern.",
  "E": "PEF variability supports asthma, not COPD."}),
"copd-2": ("Management", {
  "A": "ICS reduces exacerbations in selected patients but does not slow FEV1 decline.",
  "B": "Long-acting bronchodilators improve symptoms but do not slow decline.",
  "D": "Long-term antibiotics are for selected frequent exacerbators only.",
  "E": "Mucolytics may reduce exacerbations in some patients but do not slow decline."}),
"copd-3": ("Exacerbations", {
  "A": "94–98% is the usual target for others; it risks hypercapnia in COPD.",
  "C": "80–85% is too low.",
  "D": "100% risks CO2 retention.",
  "E": "Above 95% risks CO2 retention."}),
"tb-2": ("Adverse effects", {
  "A": "Isoniazid causes peripheral neuropathy and hepatitis.",
  "B": "Rifampicin causes orange secretions, hepatitis and drug interactions.",
  "C": "Pyrazinamide causes arthralgia, gout and hepatitis.",
  "E": "Streptomycin causes ototoxicity and nephrotoxicity."}),
"tb-1": ("Treatment of drug-susceptible TB", {
  "B": "Six months of all four drugs is unnecessary; Z and E stop after 2 months.",
  "C": "The phases are in the wrong order.",
  "D": "9HR is an outdated regimen.",
  "E": "Streptomycin-based regimens are no longer standard for new patients."}),
"tb-3": ("Adverse effects", {
  "A": "There is a major interaction: rifampicin induces liver enzymes.",
  "C": "Isoniazid does not increase oestrogen levels.",
  "D": "TB treatment must not be interrupted.",
  "E": "Doubling doses is dangerous and doesn't help contraception."}),
"tb-4": ("Treatment of drug-susceptible TB", {
  "A": "Pyridoxine does not prevent hepatitis.",
  "C": "Optic neuritis is from ethambutol, and pyridoxine doesn't prevent it.",
  "D": "Gout is from pyrazinamide.",
  "E": "Pyridoxine does not affect absorption."}),
"tb-5": ("Treatment of drug-susceptible TB", {
  "A": "One week is too early to assess response.",
  "C": "Waiting until the end misses early treatment failure.",
  "D": "Monitoring is needed.",
  "E": "Treatment usually finishes at 6 months."}),
"dengue-1": ("Outpatient care", {
  "A": "Paracetamol is the recommended antipyretic.",
  "B": "ORS is encouraged.",
  "D": "Domperidone is not contraindicated in dengue.",
  "E": "Oral fluids are encouraged."}),
"dengue-2": ("Diagnosis", {
  "A": "NS1 is most useful early (days 1–5) and falls later.",
  "C": "IgM is usually negative before day 5.",
  "D": "NS1 does not indicate severity.",
  "E": "A negative NS1 does not exclude dengue."}),
"dengue-3": ("Warning signs (need admission)", {
  "A": "High fever is typical of the febrile phase.",
  "B": "Rash is a common feature, not a warning sign.",
  "D": "Myalgia is common.",
  "E": "Retro-orbital pain is common."}),
"dengue-4": ("Shock", {
  "A": "Recovery is not associated with tachycardia and cold peripheries.",
  "C": "Hypotensive shock means low systolic BP; here systolic is maintained.",
  "D": "Fluid overload presents with breathlessness and crackles, usually in recovery.",
  "E": "Day 5 is typically the critical phase, and these are signs of shock."}),
"dengue-5": ("Diagnosis", {
  "A": "1 hour is not the legal requirement.",
  "C": "3 days is too late.",
  "D": "1 week applies to some other diseases, such as TB.",
  "E": "1 month is far too late."}),
"tobacco-1": ("Approach", {
  "A": "The 5As are for smokers ready to quit.",
  "C": "Medication without motivation is unlikely to work.",
  "D": "Psychiatry referral is not routinely needed.",
  "E": "Brief motivational intervention should always be offered."}),
"tobacco-2": ("Treatment", {
  "A": "NRT is safe in epilepsy.",
  "B": "NRT is safe in epilepsy.",
  "C": "Varenicline is not contraindicated in epilepsy (use with caution).",
  "E": "NRT is safe in epilepsy."}),
}
