# -*- coding: utf-8 -*-
"""构建 2020-12-2 的 patch.json（答案全部来自 data/raw/2020-12-2_ans.txt 答案详解）。"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.stdout.reconfigure(encoding="utf-8")

paper = json.load(open(os.path.join(ROOT, "data", "papers", "2020-12-2.json"), encoding="utf-8"))

# ---------------- listening ----------------
LANS = {
    1: "B", 2: "A", 3: "C", 4: "B", 5: "D", 6: "D", 7: "C", 8: "A",
    9: "C", 10: "D", 11: "B", 12: "B", 13: "D", 14: "A", 15: "A",
    16: "C", 17: "D", 18: "C", 19: "D", 20: "D", 21: "A", 22: "C",
    23: "D", 24: "B", 25: "B",
}
OPT_FIX = {
    10: ["Active consumption.", "Direct correlation.",
         "Individual association.", "Mental visualization."],
    11: ["Enabling them to simplify their mathematical formulas.",
         "Helping them determine what to sell and at what price.",
         "Enabling them to sell their products at a higher price.",
         "Helping them advertise a greater variety of products."],
    16: ["It overlooked the possibility that emotions may be controlled.",
         "It ignored the fact that emotions are personal and subjective.",
         "It classified emotions simply as either positive or negative.",
         "It measured positive and negative emotions independently."],
    25: ["Getting acquainted with the human resources personnel.",
         "Finding out why the company provides the job opening.",
         "Figuring out what benefits the company is able to offer them.",
         "Tailoring their expectations to the company's long-term goal."],
}

qs = []
for q in paper["listening"]["questions"]:
    no = q["no"]
    opts = OPT_FIX.get(no, list(q["options"]))
    qs.append({"no": no, "section": q["section"], "options": opts, "answer": LANS[no]})

listening = {
    "has_audio": paper["listening"].get("has_audio", True),
    "audio": paper["listening"].get("audio", ""),
    "questions": qs,
}

# ---------------- banked cloze ----------------
bc = paper["reading"]["banked_cloze"]
word_bank = [dict(w) for w in bc["word_bank"]]
for w in word_bank:
    if w["key"] == "I" and not w["word"]:
        w["word"] = "scale"
cloze_answers = {"26": "N", "27": "I", "28": "F", "29": "J", "30": "G",
                 "31": "D", "32": "B", "33": "H", "34": "M", "35": "E"}
banked_cloze = {"passage": bc["passage"], "word_bank": word_bank, "answers": cloze_answers}

# ---------------- paragraph matching ----------------
PARAS = [
 ("A", "Our world is full of mostly untold stories of slow hope, driven by the idea that change is possible. They are 'slow' in their unfolding, and they are slow because they come with setbacks."),
 ("B", "At the beginning of time, so goes the myth, humans suffered, shivering in the cold and dark until the titan（巨人）Prometheus stole fire from the gods. Just as in the myth, technology—first fire and stone tools, and later farming, the steam engine and industry, fossil fuels, chemicals and nuclear power—has allowed us to alter and control the natural world. The myth also reminds us that these advances have come at a price: as a punishment for Prometheus' crime, the gods created Pandora, and they gave her a box filled with evils and curses. When Pandora's box was opened, it unleashed"),
 ("C", "Today we can no longer ignore the ecological curses that we have released in our search for warmth and comfort. In engineering and exploiting and transforming our habitat, we have opened tens of thousands of Pandora's boxes. In recent decades, environmental threats have expanded beyond regional boundaries to have global reach and, most hauntingly, are multiplying at a dizzying rate. On a regular basis, we are reminded that we are running out of time. Year after year, faster and faster, consumption outpaces the biological capacity of our planet. Stories of accelerated catastrophe multiply. We fear the breakdown of the electric grid, the end of non-renewable resources, the expansion of deserts, the loss of islands, and the pollution of our air and water."),
 ("D", "Acceleration is the signature of our time. Populations and economic activity grew slowly for much of human history. For thousands of years and well into early modern times, world economies saw no growth at all, but from around the mid-19th century and again, in particular, since the mid-20th, the real GDP has increased at an enormous speed, and so has human consumption. In the Middle Ages, households in Central Europe might have owned fewer than 30 objects on average; in 1900, this number had increased to 400, and in 2020 to 15,000. The acceleration of human production, consumption and travel has changed the animate and inanimate spheres. It has echoed through natural processes on which humans depend. Species extinction, deforestation, damming of rivers, occurrence of floods, the depletion of ozone, the degradation of ocean systems and many other areas are all experiencing acceleration. If represented graphically, the curve for all these changes looks rather like that well-known hockey stick: with little change over millennia（数千年）and a dramatic upswing over the past decades."),
 ("E", "Some of today's narratives about the future seem to suggest that we too, like Prometheus, will be saved by a new Hercules, a divine engineer, someone who will mastermind, manoeuvre and might transcend once and for all the terrestrial constraints of rising temperatures, lack of energy, scarcity of food, lack of space, mountains of waste, polluted water—you name it."),
 ("F", "Yet, if we envisage our salvation to come from a deus ex machina（解围之神）, from a divine engineer or a tech solutionist who will miraculously conjure up a new source of energy or another cure-all with revolutionary potency, we might be looking in the wrong place. The fact that we now imagine our planet as a whole does not mean that the 'rescue' of our planet will come with one big global stroke of genius and technology. It will more likely come by many small acts. Global heating and environmental degradation are not technological problems. They are highly political issues that are informed by powerful interests. Moreover, if history is a guide, then we can assume that any major transformations will once again be followed by a huge set of unintended consequences. So what do we do?"),
 ("G", "This much is clear: we need to find ways that help us flatten the hockey-stick curves that reflect our ever-faster pace of ecological destruction and social acceleration. If we acknowledge that human manipulation of the Earth has been a destructive force, we can also imagine that human endeavours can help us build a less destructive world in the centuries to come. We might keep making mistakes. But we will also keep learning from our mistakes."),
 ("H", "To counter the fears of disaster, we need to identify stories, visions and actions that work quietly towards a more hopeful future. Instead of one big narrative, a story of unexpected rescue by a larger-than-life hero, we need multiple stories: we need stories, not only of what Rob Nixon of Princeton University has called the 'slow violence' of environmental degradation (that is, the damage that is often invisible at first and develops slowly and gradually), but also stories of what I call 'slow hope'."),
 ("I", "We need an acknowledgement of our present ecological plight but also a language of positive change, visions of a better future. In The Principle of Hope (1954—1959), Ernst Bloch, one of the leading philosophers of the future, wrote that 'the most tragic form of loss... is the loss of the capacity to imagine that things could be different'. We need to identify visions and paths that will help us imagine a different, more just and more ecological world. Hope, for Bloch, has its starting point in fear, in uncertainty, and in crisis: it is a creative force that goes hand in hand with utopian（乌托邦的）'wishful images'. It can be found in cultural products of the past—in fairy tales, in fiction, in architecture, in music, in the movies—in products of the human mind that contain 'the outlines of a better world'. What makes us 'authentic' as humans are visions of our 'potential'. In other words: living in hope makes us human."),
 ("J", "The power of small, grassroots movements to make changes that spread beyond their place of origin can be seen with the Slow Food movement, which began in Italy in the 1980s. The rise of fast-food restaurants after the Second World War produced a society full of cheap, industrially made foodstuffs. Under the leadership of Carlo Petrini, the Slow Food movement began in Piedmont, a region of Italy with a long history of poverty, violence and resistance to oppression. The movement transformed it into a region hospitable to traditional food cultures based on native plants and breeds of animals. Today, Slow Food operates in more than 160 countries, poor and rich. It has given rise to thousands of projects around the globe, representing democratic politics, food sovereignty, biodiversity and sustainable agriculture."),
 ("K", "The unscrupulous（无所顾忌的）commodification of food and the destruction of foodstuffs will continue to devastate soils, livelihoods and ecologies. Slow Food cannot undo the irresistible developments of the global food economy, but it can upset its theorists, it can 'speak differently', and it can allow people and their local food traditions and environments to flourish. Even in the United States—the fast-food nation—small farms and urban gardens are on the rise. The US Department of Agriculture provides an Urban Agriculture Toolkit and, according to a recent report, American millennials（千禧一代）are changing their diets. In 2017, 6 per cent of US consumers claimed to be strictly vegetarian, up from 1 per cent in 2014. As more people realise that 'eating is an agricultural act', as the US poet and environmental activist Wendell Berry put it in 1989, slow hope advances."),
]
paragraphs = [{"label": l, "text": t} for l, t in PARAS]

MANS = {36: "E", 37: "I", 38: "C", 39: "K", 40: "D",
        41: "G", 42: "A", 43: "F", 44: "I", 45: "B"}
STMT_FIX = {38: "Urgent attention should be paid to the ecological problems we have created in our pursuit of a comfortable life."}
mqs = []
for s in paper["reading"]["paragraph_matching"]["questions"]:
    no = s["no"]
    mqs.append({"no": no,
                "statement": STMT_FIX.get(no, s["statement"]),
                "answer": MANS[no]})
paragraph_matching = {"paragraphs": paragraphs, "questions": mqs}

# ---------------- careful reading ----------------
CANS = {46: "B", 47: "C", 48: "B", 49: "D", 50: "A",
        51: "C", 52: "D", 53: "A", 54: "B", 55: "C"}
OPT_FIX_CR = {55: ["Analysing the so-called responsibility/fault fallacy.",
                   "Avoiding hazardous traps in everyday social life.",
                   "Assuming responsibility to free oneself.",
                   "Awaiting something magical to happen."]}
passages = []
for ps in paper["reading"]["careful_reading"]["passages"]:
    pqs = []
    for q in ps["questions"]:
        no = q["no"]
        pqs.append({"no": no, "stem": q["stem"],
                    "options": OPT_FIX_CR.get(no, list(q["options"])),
                    "answer": CANS[no]})
    passages.append({"id": ps["id"], "text": ps["text"], "questions": pqs})
careful_reading = {"passages": passages}

reading = {
    "banked_cloze": banked_cloze,
    "paragraph_matching": paragraph_matching,
    "careful_reading": careful_reading,
}

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = LANS[n]
for n in range(26, 36):
    keys[str(n)] = cloze_answers[str(n)]
for n in range(36, 46):
    keys[str(n)] = MANS[n]
for n in range(46, 56):
    keys[str(n)] = CANS[n]

patch = {"listening": listening, "reading": reading, "keys": keys}
out = os.path.join(ROOT, "data", "work", "2020-12-2", "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("written", out)
print("keys count", len(keys))
