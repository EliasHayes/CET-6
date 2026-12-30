# -*- coding: utf-8 -*-
"""临时脚本：为 2022-06-1 生成 patch.json（答案全部取自 data/raw/2022-06-1_ans.txt 答案册）。"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PID = "2022-06-1"
paper = json.load(open(os.path.join(ROOT, "data", "papers", PID + ".json"), encoding="utf-8"))

# ---------------- listening ----------------
# 答案来自 ans.txt 答案详解（逐题“因此答案为X”）
LIST_ANS = {
    1: "A", 2: "B", 3: "C", 4: "A", 5: "D", 6: "D", 7: "C", 8: "D",
    9: "A", 10: "B", 11: "B", 12: "C", 13: "D", 14: "A", 15: "B",
    16: "A", 17: "D", 18: "C", 19: "C", 20: "B", 21: "A",
    22: "A", 23: "D", 24: "D", 25: "B",
}
SEC = {n: ("A" if n <= 8 else ("B" if n <= 15 else "C")) for n in range(1, 26)}

# 选项原文取自 data/raw/2022-06-1_paper.txt（清掉 OCR 粘连的题干尾巴）
OPTS = {
    1: ["He is a staff writer.", "He is an adventurer.",
        "He is an author of fiction.", "He is a father of four kids."],
    2: ["They are interested in fairy tales.", "They are curious and autonomous.",
        "They are a headache to their parents.", "They are ignorant of politics."],
    3: ["He offers them ample editorial guidance.", "He recommends model essays to them.",
        "He gives them encouragement.", "He teaches them proofreading."],
    4: ["Her tastes in books changed.", "She realized the power of reading.",
        "Her reading opened her eyes to the world.",
        "She began to perceive the world differently."],
    5: ["She is a website designer.", "She is a university graduate.",
        "She is a main street store owner.", "She is a successful entrepreneur."],
    6: ["They were repeatedly rejected by shops.", "They were popular with her classmates.",
        "They showed her natural talent.", "They were mostly failures."],
    7: ["She had a strong interest in doing it.", "She did not like ready-made clothes.",
        "She could not find clothes of her size.",
        "She found clothes in shops unaffordable."],
    8: ["Study fashion design at college.", "Improve her marketing strategy.",
        "Add designs for women.", "Expand her business."],
    9: ["Utilizing artificial intelligence to find a powerful new antibiotic.",
        "Discovering bacteria which are resistant to all known antibiotics.",
        "Identifying bacterial strains that are most harmful to human health.",
        "Removing a deadly strain of bacteria in humans with a new antibiotic."],
    10: ["Ever increasing strains of bacteria.", "Bacteria's resistance to antibiotics.",
         "The similarity between known drugs.",
         "The growing threat of bacteria to health."],
    11: ["Dispense with experimental testing.", "Predict whether compounds are toxic.",
         "Foresee human reaction to antibiotics.",
         "Combat bacteria's resistance to antibiotics."],
    12: ["By theorization.", "By generalization.", "By observation.", "By conversation."],
    13: ["They are easy to detect.", "They are well intended.",
         "They are groundless.", "They are harmless."],
    14: ["Mostly by chance.", "Basically objective.",
         "Subject to their mental alertness.", "Dependent on their analytical ability."],
    15: ["Looking the speaker in the eye.", "Listening carefully to the speaker.",
         "Measuring the speaker's breathing rate.",
         "Focusing on the speaker's facial expressions."],
    16: ["They don't treat patients with due respect.",
         "They witness a lot of doctor-patient conflicts.",
         "They have to deal with social workers' strikes.",
         "They don't care how much patients have to pay."],
    17: ["Appear submissive and grateful to doctors and nurses.",
         "Express a strong desire to be consulted or informed.",
         "Refrain from saying anything that sounds negative.",
         "Note down the names of all the doctors and nurses."],
    18: ["Cooperative.", "Appreciative.", "Passive.", "Responsive."],
    19: ["Its members work together despite risks of failure.",
         "It prioritizes recruiting young energetic members.",
         "Its members stay in touch even after it breaks up.",
         "It grows more and more mature professionally."],
    20: ["Their differences are likely to impact productivity.",
         "Their similarity is conducive to future collaboration.",
         "Their connections strengthen with the passage of time.",
         "Their mutual understanding stems from a common goal."],
    21: ["It is characterized by diversity.", "Its goals are quite inconsistent.",
         "Its members have similar backgrounds.",
         "It is connected by a unique mechanism."],
    22: ["Putting aside twenty percent of one's earnings.",
         "Spending in anticipation of becoming wealthy.",
         "Living off a small proportion of one's income.",
         "Saving as much as one can possibly manage."],
    23: ["It empowers them to cope with irrational emotions.",
         "It will guarantee the profits from their investments.",
         "It will turn them into successful financial planners.",
         "It enables them to focus on long term investments."],
    24: ["They count on others to take the responsibility.",
         "They change their investment strategy in time.",
         "They think they themselves are to blame.",
         "They persist rather than get discouraged."],
    25: ["They do not resist novel lifestyles.",
         "They do not try to keep up with others.",
         "They do not care what they have acquired.",
         "They do not pressure themselves to get rich."],
}
listening_questions = [
    {"no": n, "section": SEC[n], "options": OPTS[n], "answer": LIST_ANS[n]}
    for n in range(1, 26)
]

# ---------------- banked cloze ----------------
CLOZE_ANS = {"26": "A", "27": "B", "28": "K", "29": "H", "30": "J",
             "31": "G", "32": "L", "33": "I", "34": "E", "35": "F"}
bc = paper["reading"]["banked_cloze"]
passage = bc["passage"]
old_intro = "Questions ___26___to 35 are based on the following passage. "
assert old_intro in passage
passage = passage.replace(old_intro, "")
assert "its 26_ pleasing" in passage
passage = passage.replace("its 26_ pleasing", "its ___26___ pleasing")
assert "____30___gene- rations" in passage
passage = passage.replace("____30___gene- rations", "___30___ generations")
assert "___27___." in passage
passage = passage.replace("____27___", "___27___").replace("___27___.", "___27___.")
for a, b in (("___28___known", "___28___ known"), ("___29___waters", "___29___ waters"),
             ("___31___son", "___31___ son"), ("___34___to", "___34___ to")):
    assert a in passage, a
    passage = passage.replace(a, b)
blanks = re.findall(r"___(\d+)___", passage)
assert sorted(blanks, key=int) == [str(i) for i in range(26, 36)], blanks
assert len(passage) >= 900, len(passage)

# ---------------- paragraph matching ----------------
PARAS = [
    ("A", "Fazila is a young woman that has been dealing with eczema (湿疹), a common skin condition, "
          "for the past five years, but never got it treated. The nearest hospital is an hour away, by "
          "boat and bus, and her skin condition didn't seem serious enough to make the trek, so she "
          "ignored it until a new technology brought the doctor to her. Fazila lives on one of the "
          "remote river islands in northern Bangladesh. These islands are low-lying, temporary sand "
          "islands that are continuously formed and destroyed through sand buildup and erosion. They "
          "are home to over six million people, who face repeated displacement from flooding and "
          "erosion-which may be getting worse because of climate change-and a range of health risks, "
          "including poor nutrition, malaria (疟疾) and other water-borne diseases."),
    ("B", "The most dangerous thing for these remote island dwellers is land erosion. The second is "
          "lack of access to medical supplies and doctors. There are no doctors within miles, and "
          "while child mortality and maternal death have gone down in the rest of the country, this "
          "is not the case for the islands. The medical situation is so bad that it really takes away "
          "from the quality of their life. Yet for many island erosion lose their houses, agricultural "
          "land and jobs as farmers, fishermen and day laborers. Though government hospitals are free, "
          "many people hesitate to go, citing long commutes, endless lines and questionable diagnoses. "
          "For convenience's sake, one-third of rural households visit unqualified village doctors, "
          "who rely on unscientific methods of treatment, according to a 2016 study in the peer "
          "reviewed journal Global Health Action."),
    ("C", "On the islands, there's even a colloquial (口语的) expression for the idea of making medical "
          "care your lowest priority: It's known as \"rog pushai rakha\" in Bengali, which roughly "
          "translates to \"stockpiling their diseases\"-waiting to seek medical attention until a "
          "condition becomes extremely serious. Now, a new virtual medical service called Teledaktar "
          "(TD) is trying to make health care more a portable printer for prescriptions and tools to "
          "run basic medical screenings such as blood pressure, reception and set up a makeshift "
          "(临时凑合的) medical center which consists of plastic stools and small tables borrowed from "
          "the locals' homes, a tent in case of rain and a sheet that is strung up to give the "
          "patients privacy during their session."),
    ("D", "Launched in October 2018, TD has eight centers in towns and villages across rural Bangladesh "
          "and on three islands. It is funded by a nonprofit organization founded by Bangladeshi "
          "entrepreneurs, finance and technology professionals. Inside the center, the laptop screen "
          "lights up to reveal Dr. Tina Mustahid TD's head physician, live-streamed (网络直播) from the "
          "capital city of Dhaka for free remote medical consultations. Affectionately called Doctor "
          "Apa-\"older sister\" in Bengali-by her patients, she is one of three volunteer doctors at TD."),
    ("E", "\"I diagnose them through conversation,\" says Dr. Mustahid. \"Sometimes it's really obvious "
          "things that local doctors don't have the patience to talk through with their patients. For "
          "example, a common complaint mothers come in with is that their children refuse to eat their "
          "meals. The mothers are concerned they are dealing with indigestion, but it's because they "
          "are feeding the children packaged chips which are cheap and convenient. I tell them it is "
          "ruining their appetite and ask them to cut back on unhealthy snacks.\" Dr. Mustahid says "
          "building awareness about health and nutrition is important for island patients who are cut "
          "off from mainland resources."),
    ("F", "Even off the islands, Bangladesh faces a critical deficit of health services. The country has "
          "half the doctors-per-person ratio recommended by the World Health Organization: roughly one "
          "doctor per 2,000 people, instead of one doctor per 1,000 people. And of those physicians, "
          "many are concentrated in cities: 70% of the country's population live in rural areas, yet "
          "less than 20% of health workers practice there. Over 70% of TD's 3,000 patients are female, "
          "in part because many are not comfortable speaking with local doctors who tend to be male. "
          "The rural women are mostly not literate or confident enough to travel on their own to the "
          "nearest town to visit medical facilities. Many have spent their entire lives rebuilding "
          "their homes when the islands flood. Early marriage and young motherhood, which are "
          "prevalent in these parts of Bangladesh, also contribute to the early onset of health "
          "problems."),
    ("G", "For most TD patients on the islands, Dr. Mustahid is the first big city doctor that they've "
          "ever consulted. TD doctors are not meant to treat serious illnesses or conditions that "
          "require a doctor to be physically present, such as pregnancy. But they can write "
          "prescriptions, diagnose common ailments-including digestive issues, joint pain, skin "
          "diseases, fever and the common cold-and refer patients to doctors at local hospitals. The "
          "visit is also an opportunity for the patients, especially women, to air their concerns "
          "about aging, motherhood and reproductive health according to Dr. Mustahid. The doctors also "
          "offer health, dietary and lifestyle advice where necessary, including insight on everything "
          "from recognizing postnatal (产后的) depression to daily exercise. Dr. Mustahid intense."),
    ("H", "After a few sessions about general health issues Fazila finally opened up about something "
          "else that was bothering her: her persistent skin condition. It can get expensive to travel "
          "to the doctor, so usually the women living on the islands describe their illness to their "
          "husbands. The husbands then go to the pharmacy, try to describe the issue and return home "
          "with some random medicines. Nothing worked for Fazila until she started seeing Dr. Apa."),
    ("I", "Other nonprofits are also starting to provide health services on the islands. A local "
          "non-governmental organization called Friendship operates floating boat hospitals that "
          "provide health services to islands all over Bangladesh, docking at each for two months at "
          "a time. Friendship also runs satellite clinics in which one doctor and one clinic aide who "
          "are residents of the community disperse health and hygiene information."),
    ("J", "TD still has a few major challenges. Many residents complain the medicines they are "
          "prescribed are sometimes unaffordable, but the government isn't doing enough for them. "
          "Patients often ask why the medicine isn't free along with the consultation from the "
          "doctors. The organizations are linked to local pharmacies and offer discounts to the "
          "patients and make sure to prescribe the most cost-effective brands, but still many "
          "residents can't afford even that."),
    ("K", "Nevertheless, TD's remote consultations seem to be popular: Of 3,000 patients, at least 200 "
          "have returned for follow-ups, according to TD. The reason, explains one resident, might be "
          "the simple gesture of treating the island inhabitants with respect. \"Dr. Apa is patient,\" "
          "he says, \"At government hospitals, the doctors treat us very badly, but here they listen "
          "to us, I can repeat myself many times and no one gets annoyed.\""),
]
MATCH_ANS = {36: "E", 37: "B", 38: "J", 39: "D", 40: "K",
             41: "F", 42: "C", 43: "G", 44: "A", 45: "H"}
pm = paper["reading"]["paragraph_matching"]
match_questions = []
for q in pm["questions"]:
    match_questions.append({"no": q["no"], "statement": q["statement"],
                            "answer": MATCH_ANS[q["no"]]})
assert [q["no"] for q in match_questions] == list(range(36, 46))

# ---------------- careful reading ----------------
CR_ANS = {46: "B", 47: "A", 48: "C", 49: "D", 50: "B",
          51: "A", 52: "D", 53: "A", 54: "C", 55: "D"}
cr = paper["reading"]["careful_reading"]
p1_text = cr["passages"][0]["text"]
p2_text = cr["passages"][1]["text"]
p1_qs = {q["no"]: q for q in cr["passages"][0]["questions"]}
p2_qs = {q["no"]: q for q in cr["passages"][1]["questions"]}

p1_questions = []
for n in (46, 47, 48, 49):
    q = p1_qs[n]
    p1_questions.append({"no": n, "stem": q["stem"], "options": list(q["options"]),
                         "answer": CR_ANS[n]})
# 50 题题干在 paper.txt OCR 中缺失（答案册 50 题定位词为 advantage / financial aid），
# 按答案册定位词补写题干，选项取自 paper.txt
p1_questions.append({
    "no": 50,
    "stem": "What advantage does the author say the current model of education offers concerning financial aid?",
    "options": ["Every student can choose the institution they wish to attend.",
                "All students can benefit from a diversified student population.",
                "All students will be able to earn a place on university campus.",
                "Less privileged students will be more competitive at elite schools."],
    "answer": CR_ANS[50],
})

p2_questions = []
q51 = p2_qs[51]
p2_questions.append({"no": 51, "stem": q51["stem"], "options": list(q51["options"]),
                     "answer": CR_ANS[51]})
q52 = p2_qs[52]
o52 = list(q52["options"])
o52[2] = "It is collective wisdom that helps people interact with new ideas."
p2_questions.append({"no": 52, "stem": q52["stem"], "options": o52, "answer": CR_ANS[52]})
p2_questions.append({
    "no": 53,
    "stem": "What does Daniel Kahneman think is the problem of testing new ideas with existing beliefs?",
    "options": ["It may lead to incorrect judgment.",
                "It makes no use of common sense.",
                "It fails to correct mistakes through serious reasoning.",
                "It can produce psychologically unacceptable outcomes."],
    "answer": CR_ANS[53],
})
q54 = p2_qs[54]
p2_questions.append({"no": 54, "stem": q54["stem"], "options": list(q54["options"]),
                     "answer": CR_ANS[54]})
p2_questions.append({
    "no": 55,
    "stem": "What message does the author try to convey at the end of the passage?",
    "options": ["Multiple perspectives stimulate people's interest in exploring the unknown.",
                "Individuals can enhance their overall capabilities by interacting with others.",
                "Individuals should think freely to break from the restrictions of common sense.",
                "Collaborative efforts can overcome individual's limitations in scientific inquiry."],
    "answer": CR_ANS[55],
})

careful = {
    "passages": [
        {"id": 1, "text": p1_text, "questions": p1_questions},
        {"id": 2, "text": p2_text, "questions": p2_questions},
    ]
}

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = LIST_ANS[n]
for n in range(26, 36):
    keys[str(n)] = CLOZE_ANS[str(n)]
for n in range(36, 46):
    keys[str(n)] = MATCH_ANS[n]
for n in range(46, 56):
    keys[str(n)] = CR_ANS[n]
assert len(keys) == 55

patch = {
    "listening": {"questions": listening_questions},
    "reading": {
        "banked_cloze": {"passage": passage, "word_bank": bc["word_bank"],
                         "answers": CLOZE_ANS},
        "paragraph_matching": {
            "paragraphs": [{"label": l, "text": t} for l, t in PARAS],
            "questions": match_questions,
        },
        "careful_reading": careful,
    },
    "keys": keys,
}

out = os.path.join(ROOT, "data", "work", PID, "patch.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("written", out, os.path.getsize(out))
print("cloze passage len", len(passage), "blanks", re.findall(r"___(\d+)___", passage))
print("paras", [l for l, _ in PARAS], [len(t) for _, t in PARAS])
