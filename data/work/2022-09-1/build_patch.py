# -*- coding: utf-8 -*-
"""构建 data/work/2022-09-1/patch.json"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
paper = json.load(open(os.path.join(ROOT, "data", "papers", "2022-09-1.json"), encoding="utf-8"))

patch = {}

# ---------------- listening ----------------
qs = paper["listening"]["questions"]
by_no = {q["no"]: q for q in qs}

# 答案（据答案册 2022-09-1_ans.txt 逐题“因此答案为X”）
lis_ans = {
    1: "C", 2: "D", 3: "A", 4: "B", 5: "C", 6: "B", 7: "B", 8: "D",
    9: "D", 10: "C", 11: "A", 12: "D", 13: "C", 14: "B", 15: "A",
    16: "D", 17: "A", 18: "A", 19: "B", 20: "C", 21: "D", 22: "B",
    23: "C", 24: "A", 25: "B",
}
for n, a in lis_ans.items():
    by_no[n]["answer"] = a

# 选项补全 / 清理 OCR 噪声
by_no[10]["options"][3] = "Help children understand advertising's intent."
by_no[11]["options"] = [
    "Their limited cognitive ability.",
    "Their strong natural curiosity.",
    "Their admiration for celebrities.",
    "Their lack of social experience.",
]
by_no[18]["options"][3] = "They compete intensely for romantic partners."
by_no[23]["options"][1] = "It has to do with short-term memory for listening comprehension."
by_no[25]["options"][3] = "Confident people were unaffected by high-arousal music."
by_no[7]["options"][2] = "Check the references of the flat owner."
by_no[8]["options"][3] = "She will have plenty of space for her shoes."
by_no[23]["options"][2] = "It depends on the overlap in processing different kinds of information."

patch["listening"] = {"questions": qs}

# ---------------- reading: banked cloze ----------------
bc = paper["reading"]["banked_cloze"]
p = bc["passage"]
p = p.replace("at an ____31___ pace", "at an ___31___ pace")
p = p.replace(
    "In addition, pasture land.",
    "In addition, large ___32___ of the pigeons' nesting territory were being cleared away for planting crops and creating pasture land.",
)
p = p.replace(" F) refuge", "")
bc["passage"] = p

bank = {w["key"]: w["word"] for w in bc["word_bank"]}
bank.update({"F": "refuge", "H": "infinite", "M": "edible"})
bc["word_bank"] = [{"key": k, "word": bank[k]} for k in "ABCDEFGHIJKLMNO"]

bc["answers"] = {
    "26": "L", "27": "A", "28": "I", "29": "M", "30": "O",
    "31": "B", "32": "C", "33": "H", "34": "N", "35": "D",
}

# ---------------- reading: paragraph matching ----------------
paras = [
    ("A", "As computer coding has become an increasingly sought-after skill, more K-12 schools are working it into their curriculums. Some states have considered allowing students to forgo（放弃）foreign language for coding classes, despite opposition from educators."),
    ("B", "There's a debate over whether it's appropriate to teach coding in elementary schools, with fierce opinions on each side. When it comes to allowing coding to fill foreign language requirements, though, most educators agree: Coding should be added to curriculums, but not at the expense of foreign language classes."),
    ("C", "The idea is that computer programming is a language, allowing people to communicate with machines and programs. It's the language of the 21st century and more valuable than a natural language, some advocates argue. The computer science field is growing faster than schools can keep up because of budget constraints and a lack of skills training for teachers."),
    ("D", "According to the 2016 U.S. News/Raytheon STEM Index, computer science jobs have helped boost wages in the U.S., and computer-related jobs hold the top seven positions in STEM fields for highest number of workers. Foreign language interest, on the other hand, is declining for the first time since 1995. The number of higher education language enrollments declined between 2009 and 2013 by more than 111,000 spots, according to the Modern Language Association of America."),
    ("E", "\"I think the opportunity to give people a choice is important,\" says Florida state Senator Jeremy Ring, who introduced a bill last year that would allow Florida students to choose between foreign language and coding classes for the purpose of university admissions requirements. \"I think if you're going to give two years of language in high school, you might as well do computer coding.\""),
    ("F", "The Florida bill died this year after passing 35:5 in the state Senate when the full Legislature failed to take action. It would have been the first state to try this initiative. Ring says that although he will be out of office, an identical bill will be reintroduced within the next year by others on his behalf. \"In the speech I gave on the Senate floor, I said, 'We can be the first state to do this, or we can be the 50th state to do it. It's our choice. It's going to happen,'\" Ring says."),
    ("G", "A Kentucky bill similar to the one in Florida was met with complaints from educators, and was then amended to promote computer science education initiatives with no mention of foreign language requirements. Instead, the state will provide support for higher quality certified teachers for programming classes. Under the Washington bill, public universities would accept two years of computer science classes in place of two years of foreign language for admission purposes. A report detailing the opinions of state university officials is due to the Legislature by November 2017."),
    ("H", "Texas passed a bill in 2013 that allows students to substitute computer coding only after they have attempted and performed poorly in a foreign language class. Srini Mandyam, CTO and co-founder of kid-friendly instructional coding company Tynker, believes allowing students to forgo foreign language because they struggle with it is unproductive because every subject, whether art, math or language, is a significant contribution to a well-rounded existence. \"Many students don't fare well with algebra but we never discuss eliminating it or... say chemistry is now counted as an algebra class,\" he said via email. \"We teach algebra because it's important and we should teach foreign language and coding for the same reason. Exposure to a wide breadth of subjects and material results in well-rounded students who are able to make informed decisions... about what they want to pursue.\""),
    ("I", "Computer science courses already fulfill a math or science high school graduation requirement in 28 states and the District of Columbia, up from only 12 states in 2013. And while advocates of the bills say they should count as foreign language instead, opponents stress the importance of balancing computer and foreign language skills."),
    ("J", "Studies show that bilingualism（双语）correlates with cognitive development, intelligence, memory and problem solving abilities, according to the American Council on the Teaching of Foreign Languages. A 2007 study showed that foreign language students outperformed their non-foreign language peers on standardized tests after only two to three years of study. And while a 2014 report from German and American universities suggests that programmers are using language (but not mathematical) regions of the brain when understanding code, critics remain wary. They say that regardless of cognitive functions, being monolingual is a disadvantage in the increasingly international economy, even if English has become the de facto（事实上的）language of business."),
    ("K", "\"Our world is shrinking but its problems are really growing,\" says ACTFL National Language Teacher of the Year Ted Zarrow, who teaches high school Latin in Westwood, Massachusetts, and has also studied Spanish, French, German, Italian and Greek. \"We need to find a way to put ourselves at the global table and to treat each other with mutual respect. And learning languages allows us to do that because language is not part of culture, language is culture.\""),
    ("L", "Even with the benefits and skill sets languages provide, recruiters and employers value computer skills more. According to the National Association of Colleges and Employers' 2016 report, study abroad and foreign language fluency were not very influential in the employee hiring processes, but 55 percent of employers looked for computer skills on applicants' resumes. However, although 2016 computer science graduates can expect to make the second highest starting salary compared with other jobs this year, the Bureau of Labor predicts the demand for computer programmers will decrease 8 percent or by 26,500 jobs by 2024."),
    ("M", "Ring says foreign language skills are important, but expresses doubt that school districts could work both coding and language into their curriculum in a significant way because they lack the time in the school day. \"Nothing against language,\" he says. \"I just think it's something you have to start early and not just have something that you do for a couple of years in high school,\" he says."),
    ("N", "Zarrow agrees that foreign language education should begin earlier, but says it is possible to work both computer programming and foreign language learning into schools evenly. He suggests an immersive, dual language program where students spend half the day in English and half the day in another language, as several schools around the country have successfully implemented."),
    ("O", "Though the benefits of computer programming skills are vast, foreign language and coding experts agree that computer science should be negotiated into curriculums rather than replacing foreign language outright. Mandyam says the two skill sets are essential but unrelated. \"Coding is an incredibly important 21st century skill for our kids to learn, and that's why we spend so much time trying to teach it,\" Mandyam says via email. \"But I believe it is the same as or even really comparable to learning a foreign language. It would be a shame to lose something so important for the sake of adding something else, even something as important as coding. Clearly, education leaders must figure out a way to teach both.\""),
]

stmts = {
    36: ("Employers attach more importance to applicants' computer skills than their language competence.", "L"),
    37: ("One U.S. state senator proposed that high school students be allowed to study either foreign language or computer coding.", "E"),
    38: ("Learning languages broadens students' international perspective and nurtures mutual respect among peoples, according to a high school language teacher.", "K"),
    39: ("One U.S. state will see to it that programming classes are taught by quality teachers.", "G"),
    40: ("Statistics show while computer-related jobs have been on the rise, foreign languages have become less appealing to American students since mid-1990s.", "D"),
    41: ("All school subjects are said to be essential to students' well-rounded development.", "H"),
    42: ("There is consensus among most educators that coding should be taught in schools but should not replace foreign language.", "B"),
    43: ("One study showed that foreign language learning improved students' academic performance.", "J"),
    44: ("Being short of funding and qualified teachers, schools lag behind the fast developing computer science field.", "C"),
    45: ("A distinguished high school language teacher also believes it is advisable to start learning a foreign language at an earlier age.", "N"),
}

pm = paper["reading"]["paragraph_matching"]
pm["paragraphs"] = [{"label": l, "text": t} for l, t in paras]
pm["questions"] = [
    {"no": n, "statement": stmts[n][0], "answer": stmts[n][1]} for n in range(36, 46)
]

# ---------------- reading: careful reading ----------------
cr = paper["reading"]["careful_reading"]
p1, p2 = cr["passages"][0], cr["passages"][1]
q1 = {q["no"]: q for q in p1["questions"]}
q2 = {q["no"]: q for q in p2["questions"]}

q1[46]["answer"] = "D"
q1[47]["stem"] = "What does the suspension of Ant Group Co.'s stock offering suggest?"
q1[47]["options"] = [
    "All attempts to evade regulation are doomed to failure.",
    "All attempts to monopolize sales must be cracked down.",
    "All companies must be regulated by the government.",
    "All companies, domestic or foreign, are created equal.",
]
q1[47]["answer"] = "C"
q1[48]["answer"] = "A"
q1[49]["options"][1] = "They have considered regulatory action to promote fair competition."
q1[49]["answer"] = "B"
q1[50]["options"][2] = "They are becoming untrustworthy."
q1[50]["answer"] = "C"

q2[51]["options"][2] = "It appeals to people in places with favorable geographical conditions."
q2[51]["answer"] = "D"
q2[52]["answer"] = "B"
q2[53]["answer"] = "D"
q2[54]["answer"] = "A"
q2[55]["options"][3] = "Give favorable comments about their services."
q2[55]["answer"] = "C"

patch["reading"] = {
    "banked_cloze": bc,
    "paragraph_matching": pm,
    "careful_reading": cr,
}

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = lis_ans[n]
for n in range(26, 36):
    keys[str(n)] = bc["answers"][str(n)]
for n in range(36, 46):
    keys[str(n)] = stmts[n][1]
for n, q in sorted(list(q1.items()) + list(q2.items())):
    keys[str(n)] = q["answer"]
patch["keys"] = keys

out = os.path.join(ROOT, "data", "work", "2022-09-1", "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("written", out)
print("keys:", json.dumps(keys, ensure_ascii=False))
