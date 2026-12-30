# -*- coding: utf-8 -*-
"""Build data/work/2021-06-3/patch.json for paper 2021-06-3."""
import copy
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\allproject\trae\CET-6"
PID = "2021-06-3"
PAPER = os.path.join(ROOT, "data", "papers", PID + ".json")
OUT = os.path.join(ROOT, "data", "work", PID, "patch.json")

paper = json.load(open(PAPER, encoding="utf-8"))
rc = paper["reading"]

# ---------------------------------------------------------------- cloze
cloze_passage = (
    "At 43, I've reached the stage where women are warned to watch out for the creeping sadness of "
    "middle age. We're served up an endless stream of advice on \"how to survive your 40s\", as if "
    "we're in the [...] of a slow limp toward ___26___, our value, attractiveness and power supposedly "
    "___27___ by the vanishing of youth. But I don't feel like I'm fading into ___28___: I feel more "
    "seen than I ever have, and for the first time in my life, I have a clear-eyed view of myself that "
    "is ___29___ compassionate and accepting. When I look in the mirror, I'm proud of who I am--even "
    "those \"broken\" parts that for so long seemed impossible to love. So when advertisers try to sell "
    "me ways to \"turn back the clock\", I have to ___30___ a laugh. I wouldn't go back to the crippling "
    "self-consciousness of my youth if you paid me. This hard-won sense of self-acceptance is one of "
    "the joys of being an older woman. But it's a narrative often ___31___ out by the shame that "
    "marketers rely on to peddle us their diet pills, miracle face creams and breathable yoga pants as "
    "if self-love is a ___32___ commodity. For some women I know, this sense of trust and self-belief "
    "later in life gave them the courage to leave dysfunctional relationships or ___33___ on new career "
    "paths. Others talked about enjoying their own company, of growth through ___34___, deepening bonds "
    "of friendships, the ability to be more compassionate, less judgmental and to listen more and "
    "appreciate the small pleasures. Life past 40 is far from smooth sailing, but it's so much more "
    "than the reductive ___35___ we see in women's magazines and on the Hollywood big screen."
)

word_bank = [
    {"key": "A", "word": "adversity"},
    {"key": "B", "word": "authentic"},
    {"key": "C", "word": "convey"},
    {"key": "D", "word": "depictions"},
    {"key": "E", "word": "diminished"},
    {"key": "F", "word": "drowned"},
    {"key": "G", "word": "embark"},
    {"key": "H", "word": "fragility"},
    {"key": "I", "word": "neglected"},
    {"key": "J", "word": "obscurity"},
    {"key": "K", "word": "outlines"},
    {"key": "L", "word": "prevalent"},
    {"key": "M", "word": "purchasable"},
    {"key": "N", "word": "submit"},
    {"key": "O", "word": "suppress"},
]

cloze_answers = {
    "26": "H", "27": "E", "28": "J", "29": "B", "30": "O",
    "31": "F", "32": "M", "33": "G", "34": "A", "35": "D",
}

# ---------------------------------------------------------------- matching
paras = copy.deepcopy(rc["paragraph_matching"]["paragraphs"])
for p in paras:
    if p["label"] == "D":
        p["text"] = p["text"].replace(" 六级2021年6月48", "")
    if p["label"] == "K":
        p["text"] = p["text"].split(" happen，\"he says")[0]
        p["text"] = p["text"].replace("theabilitytopre-sell", "the ability to pre-sell")
        p["text"] = p["text"].replace('he says.""I think', 'he says."I think')
        p["text"] = p["text"].strip()

# paragraph L: raw paper OCR lost the beginning of it; keep the surviving fragment only
paras.append({
    "label": "L",
    "text": ("... happen,\" he says. Referring to a line from Jurassic Park（侏罗纪公园）, he adds: "
             "\"People are too busy ..."),
})

statements = [
    (36, "There is an ongoing debate among the public as to whether the images of deceased celebrities should be recreated.", "G"),
    (37, "The CGI technology allows the image of the deceased James Dean to be presented to young people in new settings.", "C"),
    (38, "It is very likely that the CGI-recreated image of a deceased celebrity will fail to match the real actor especially in facial expressions.", "J"),
    (39, "The use of digital technology can bring images of deceased celebrities back to the screen.", "A"),
    (40, "Recreating a deceased famous actor or actress may violate their legitimate rights.", "F"),
    (41, "More CGI-recreated images of deceased celebrities are expected to appear on screen.", "L"),
    (42, "The image of James Dean will be recreated on screen with his voice dubbed by someone else.", "B"),
    (43, "However advanced the CGI technology is, the recreated image will differ in a way from the real actor.", "H"),
    (44, "A lot of actors today are likely to make use of the CGI technology to have their images stored for the benefit of their families.", "E"),
    (45, "Some actors are concerned that they may lose jobs because of the CGI technology.", "I"),
]
matching_questions = [{"no": n, "statement": s, "answer": a} for n, s, a in statements]

# ---------------------------------------------------------------- careful
p1 = copy.deepcopy(rc["careful_reading"]["passages"][0])
p1["text"] = p1["text"].replace(" 六级2021年6月50 ", " ").replace("workplacehumans", "workplace humans")
q46 = p1["questions"][0]
q46["stem"] = "What do we learn from the passage about creativity?"
q46["options"][0] = "It develops best when people are spiritually prepared."
q46["answer"] = "D"
p1["questions"][1]["answer"] = "B"
p1["questions"][2]["answer"] = "C"
p1["questions"][3]["answer"] = "B"
p1["questions"][4]["options"][3] = "Focusing on meeting the needs of under-privileged students."
p1["questions"][4]["answer"] = "C"

p2_text = (
    "Emulating your conversation partner's actions is a common human behavior classified as "
    "\"mirroring\" and has been known and studied by psychologists for years. We all tend to "
    "subconsciously copy gestures of people we like. But why do we act like this?\n\n"
    "As a rule, mirroring means that conversationalists enjoy their communication and that there's a "
    "certain level of agreement between them. The topic of discussion is equally interesting for both "
    "and they know their interests meet.\n\n"
    "Repeating someone's behavior is typical of talented communicators, not always because the person "
    "is sympathetic, but because there is a goal to be achieved. This way new idols have been brought "
    "to the stage: politicians, celebrities, and other big names. Popular culture makes people want to "
    "look popular, and act and speak like popular people.\n\n"
    "Nowadays celebrities steal lyrics from each other and struggle with copyright violation "
    "accusations or straightforwardly claim themselves to be the authors, even though all the work was "
    "done by other people. Among celebrities, it's trendy nowadays to use their own speech writers as "
    "politicians do. The so-called \"ghostwriting\" can take various forms: books, articles, "
    "autobiographies, and even social media posts.\n\n"
    "Who is a true copycat（抄袭者）and who gets copycatted? Sometimes, it is a hard nut to crack "
    "without an expert's help. But new authorship defending methods based on identifying individual "
    "writing patterns are already here. Their aim is to protect intellectual property. Using "
    "scientific methods, some of them can define authorship with 85% accuracy.\n\n"
    "Writing is not an easy craft to master. If you want to write like a professional without "
    "plagiarism（抄袭）, there are a few lessons to learn and the first one is: \"Copy from one, it's "
    "plagiarism, copy from two, it's research.\" The correct interpretation of this statement is not "
    "about copying, but rather about creating your own style. When you study an author's writing "
    "style, don't stop on a single one, but explore numerous styles instead. Examine types of "
    "sentences they use, pay attention to their metaphors, and focus on stories you feel you could "
    "write a pretty cool sequel（续篇）to.\n\n"
    "Imitation is rather paradoxical. As an integral part of learning, it brings about positive "
    "changes, making people develop and grow. However, it may do a lot of harm. Copying someone's "
    "thoughts, ideas or inventions is completely unacceptable. It infringes on intellectual property "
    "rights of others.\n\n"
    "Still, many things we do are about copying others one way or another. So if you want to "
    "compliment committing plagiarism."
)

p2_questions = [
    {"no": 51, "stem": "What do people tend to do while engaging in a conversation?",
     "options": [
         "Repeat what their partners say one way or another.",
         "Focus as much as possible on topics of mutual interest.",
         "Imitate their partners' gestures without their knowing it.",
         "Observe carefully how their partners make use of gestures.",
     ], "answer": "C"},
    {"no": 52, "stem": "When does mirroring usually take place in a conversation?",
     "options": [
         "When both sides are sympathetic with each other",
         "When both sides have a lot of things in common.",
         "When both sides make interesting contributions.",
         "When both sides try to seek common ground.",
     ], "answer": "B"},
    {"no": 53, "stem": "What do we learn about popular culture?",
     "options": [
         "It encourages people to imitate.",
         "It appeals mostly to big names.",
         "It acquaints young people with their idols.",
         "It can change people's mode of cognition.",
     ], "answer": "A"},
    {"no": 54, "stem": "Why is the saying \"copy from two, it's research\" a lesson to learn?",
     "options": [
         "It facilitates the creation of one's own writing style.",
         "It helps to protect one's intellectual property rights.",
         "It fosters correct interpretation of professional writing.",
         "It enables one to write intriguing sequels to famous stories.",
     ], "answer": "A"},
    {"no": 55, "stem": "Why does the author say imitation is rather paradoxical?",
     "options": [
         "It is liable to different interpretations.",
         "It is by and large a necessary evil.",
         "It can give rise to endless disputes.",
         "It may do harm as well as good.",
     ], "answer": "D"},
]

p2 = {"id": 2, "text": p2_text, "questions": p2_questions}

# ---------------------------------------------------------------- keys
keys = {
    "26": "H", "27": "E", "28": "J", "29": "B", "30": "O", "31": "F", "32": "M", "33": "G", "34": "A",
    "35": "D", "36": "G", "37": "C", "38": "J", "39": "A", "40": "F", "41": "L", "42": "B", "43": "H",
    "44": "E", "45": "I", "46": "D", "47": "B", "48": "C", "49": "B", "50": "C", "51": "C", "52": "B",
    "53": "A", "54": "A", "55": "D",
}

patch = {
    "reading": {
        "banked_cloze": {
            "passage": cloze_passage,
            "word_bank": word_bank,
            "answers": cloze_answers,
        },
        "paragraph_matching": {
            "paragraphs": paras,
            "questions": matching_questions,
        },
        "careful_reading": {
            "passages": [p1, p2],
        },
    },
    "keys": keys,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)

print("cloze passage len:", len(cloze_passage))
print("p1 text len:", len(p1["text"]), "p2 text len:", len(p2_text))
print("paragraphs:", [p["label"] for p in paras], [len(p["text"]) for p in paras])
print("written", OUT)
