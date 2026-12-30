# -*- coding: utf-8 -*-
"""生成 data/work/2021-06-1/patch.json（答案全部来自 data/raw/2021-06-1_ans.txt 答案详解）。"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
WORK = os.path.join(ROOT, "data", "work", "2021-06-1")
PAPER = os.path.join(ROOT, "data", "papers", "2021-06-1.json")

cur = json.load(open(PAPER, encoding="utf-8"))

LIS = [
    (1, "A", ["He is going to leave his present job.",
              "He is going to attend a job interview.",
              "He will meet his new manager in two weeks.",
              "He will tell the management how he really feels."], "A"),
    (2, "A", ["It should be carefully analyzed.",
              "It should be kept private.",
              "It can be quite useful to senior managers.",
              "It can improve interviewees' job prospects."], "B"),
    (3, "A", ["It may do harm to his fellow employees.",
              "It may displease his immediate superiors.",
              "It may adversely affect his future career prospects.",
              "It may leave a negative impression on the interviewer."], "C"),
    (4, "A", ["Pour out his frustrations on a rate-your-employer website.",
              "Network with his close friends to find a better employer.",
              "Do some practice for the exit interview.",
              "Prepare a comprehensive exit report."], "A"),
    (5, "A", ["Her career as a botanist.",
              "Her latest documentary.",
              "Her month-long expedition.",
              "Her unsuccessful journey."], "B"),
    (6, "A", ["She was caught in a hurricane.",
              "She had to live like a vegetarian.",
              "She suffered from water shortage.",
              "She had to endure many hardships."], "D"),
    (7, "A", ["They could no longer bear the humidity.",
              "They had no more food in the canoe.",
              "A flood was approaching.",
              "A hurricane was coming."], "D"),
    (8, "A", ["It was memorable.",
              "It was unbearable.",
              "It was fruitful.",
              "It was uneventful."], "C"),
    (9, "B", ["It ensures the accuracy of their arguments.",
              "It diminishes laymen's interest in science.",
              "It hurts laymen's dignity and self-esteem.",
              "It makes their expressions more explicit."], "B"),
    (10, "B", ["They will see the complexity of science.",
               "They feel great respect towards scientists.",
               "They tend to disbelieve the actual science.",
               "They can learn to communicate with scientists."], "C"),
    (11, "B", ["Explain all the jargon terms.",
               "Do away with jargon terms.",
               "Find appropriate topics.",
               "Stimulate their interest."], "B"),
    (12, "B", ["There were oil deposits below a local gassy hill.",
               "The erupting gas might endanger local children.",
               "There was oil leakage along the Gulf Coast.",
               "The local gassy hill might start a huge fire."], "A"),
    (13, "B", ["The massive gas underground.",
               "Their lack of the needed skill.",
               "Their lack of suitable tools.",
               "The sand under the hill."], "D"),
    (14, "B", ["It was not as effective as he claimed.",
               "It rendered many oil workers jobless.",
               "It gave birth to the oil drilling industry.",
               "It was not popularized until years later."], "C"),
    (15, "B", ["It ruined the state's cotton and beef industries.",
               "It totally destroyed the state's rural landscape.",
               "It resulted in an oil surplus all over the world.",
               "It radically transformed the state's economy."], "D"),
    (16, "C", ["Insufficient motivation.",
               "Tough regulations.",
               "Unsuitable jobs.",
               "Bad managers."], "D"),
    (17, "C", ["Ineffective training.",
               "Toxic company culture.",
               "Overburdening of managers.",
               "Lack of regular evaluation."], "B"),
    (18, "C", ["It was based only on the perspective of employees.",
               "It provided meaningful clues to solving the problem.",
               "It was conducted from frontline managers' point of view.",
               "It collected feedback from both employers and employees."], "A"),
    (19, "C", ["It is expanding at an accelerating speed.",
               "It is bringing prosperity to the region.",
               "It is yielding an unprecedented profit.",
               "It is seeing an automation revolution."], "D"),
    (20, "C", ["It creates a lot of new jobs.",
               "It exhausts resources sooner.",
               "It causes conflicts between employers and employees.",
               "It calls for the retraining of unskilled mining workers."], "A"),
    (21, "C", ["They will wait to see its effect.",
               "They welcome it with open arms.",
               "They accept it with reservations.",
               "They are strongly opposed to it."], "C"),
    (22, "C", ["They have experienced a gradual decline since the year of 2017.",
               "Their annual death rate is about twice that of the global average.",
               "They kill more people than any infectious disease.",
               "Their cost to the nation's economy is incalculable."], "B"),
    (23, "C", ["They are not as reliable as claimed.",
               "They rise and fall from year to year.",
               "They don't reflect the changes in individual countries.",
               "They show a difference between rich and poor nations."], "C"),
    (24, "C", ["Many of them are investing heavily in infrastructure.",
               "Many of them have seen a decline in road-death rates.",
               "Many of them are following the example set by Thailand.",
               "Many of them have increasing numbers of cars on the road."], "B"),
    (25, "C", ["Foster better driving behavior.",
               "Abolish all outdated traffic rules.",
               "Provide better training for drivers.",
               "Impose heavier penalties on speeding."], "A"),
]

listening = {
    "has_audio": True,
    "audio": cur["listening"].get("audio", ""),
    "questions": [
        {"no": no, "section": sec, "options": opts, "answer": ans}
        for no, sec, opts, ans in LIS
    ],
}

CLOZE_PASSAGE = (
    "A new study has drawn a bleak picture of cultural inclusiveness reflected in the "
    "children's literature available in Australia. Dr. Helen Adam from Edith Cowan "
    "University's School of Education ___26___ the cultural diversity of children's books. "
    "She examined the books ___27___ in the kindergarten rooms of four day-care centers in "
    "Western Australia. Just 18 percent of 2,413 books in the total collection contained any "
    "___28___ of non-white people. Minority cultures were often featured in stereotypical or "
    "tokenistic ways, for example, by ___29___ Asian culture with chopsticks and traditional "
    "dress. Characters that did represent a minority culture usually had ___30___ roles in "
    "the books. The main characters were mostly Caucasian. This causes concern as it can lead "
    "to an impression that whiteness is of greater value.\n"
    "Dr. Adam said children formed impressions about 'difference' and identity from a very "
    "young age. Evidence has shown they develop own-race ___31___ from as young as three "
    "months of age. The books we share with young children can be a valuable opportunity to "
    "develop children's understanding of themselves and others. Books can also allow children "
    "to see diversity. They discover both similarities and differences between themselves and "
    "others. This can help develop understanding, acceptance and ___32___ of diversity.\n"
    "Census data has shown Australians come from more than 200 countries. They speak over 300 "
    "languages at home. Additionally, Australians belong to more than 100 different religious "
    "groups. They also work in more than 1,000 different occupations. \"Australia is a "
    "multicultural society. The current ___33___ promotion of white middle-class ideas and "
    "lifestyles risks ___34___ children from minority groups. This can give white middle-class "
    "children a sense of ___35___ or privilege,\" Dr. Adam said."
)

WORD_BANK = [
    ("A", "alienating"), ("B", "appreciation"), ("C", "bias"), ("D", "fraud"),
    ("E", "housed"), ("F", "investigated"), ("G", "overwhelming"), ("H", "portraying"),
    ("I", "representation"), ("J", "safeguarded"), ("K", "secondary"), ("L", "superiority"),
    ("M", "temperament"), ("N", "tentative"), ("O", "threshold"),
]

CLOZE_ANS = {"26": "F", "27": "E", "28": "I", "29": "H", "30": "K",
             "31": "C", "32": "B", "33": "G", "34": "A", "35": "L"}

STATEMENTS = [
    (36, "Marconi was central to our present-day understanding of communication.", "F"),
    (37, "As an adult, Marconi had an intuition that he had to be loyal to politicians in order to be influential.", "I"),
    (38, "Marconi disapproved of the use of wireless communication for commercial broadcasting.", "D"),
    (39, "Marconi's example demonstrates that theoretical concepts and experiments complement each other in making progress in science and technology.", "J"),
    (40, "Marconi's real interest lay in the development of worldwide wireless communication.", "C"),
    (41, "Marconi spent his whole life making wireless communication simple to use.", "E"),
    (42, "Because of his long-time connection with people in power, Marconi was unable to cut himself off from the fascist regime in Italy.", "K"),
    (43, "In his later years, Marconi exerted a tremendous influence on all aspects of people's life.", "G"),
    (44, "What connected the 19th century and our present time was the development of wireless communication.", "B"),
    (45, "Despite his autonomy, Marconi felt alienated and suffered from a lack of acceptance.", "H"),
]

P1_TEXT = (
    "Humans are fascinated by the source of their failings and virtues. This preoccupation "
    "inevitably leads to an old debate: whether nature or nurture moulds us more. A revolution "
    "in genetics has poised this as a modern political question about the character of our "
    "society: if personalities are hard-wired into our genes, what can governments do to help "
    "us? It feels morally questionable, yet claims of genetic selection by intelligence are "
    "making headlines.\n"
    "This is down to \"hereditarian\" (遗传论的) science and a recent paper claimed \"differences "
    "in exam performance between pupils attending selective and non-selective schools mirror "
    "the genetic differences between them\". With such an assertion, the work was predictably "
    "greeted by a lot of absurd claims about \"genetics determining academic success\". What the "
    "research revealed was the rather less surprising result: the educational benefits of "
    "selective schools largely disappear once pupils' inborn ability and socio-economic "
    "background were taken into account. It is a glimpse of the blindingly obvious and there's "
    "nothing to back strongly either a hereditary or environmental argument.\n"
    "Yet the paper does say children are \"unintentionally genetically selected\" by the school "
    "system. Central to hereditarian science is a tall claim: that identifiable variations in "
    "genetic sequences can predict an individual's aptness to learn, reason and solve problems. "
    "This is problematic on many levels. A teacher could not seriously tell a parent their "
    "child has a low genetic tendency to study when external factors clearly exist. "
    "Unlike-minded academics say the inheritability of human traits is scientifically unsound. "
    "At best there is a weak statistical association and not a causal link between DNA and "
    "intelligence. Yet sophisticated statistics are used to create an intimidatory atmosphere "
    "of scientific certainty.\n"
    "While there's an undoubted genetic basis to individual difference, it is wrong to think "
    "that socially defined groups can be genetically accounted for. The fixation on genes as "
    "destiny is surely false too. Medical predictability can rarely be based on DNA alone; the "
    "environment matters too. Something as complex as intellect is likely to be affected by "
    "many factors beyond genes. If hereditarians want to advance their cause it will require "
    "more balanced interpretation and not just acts of advocacy.\n"
    "Genetic selection is a way of exerting influence over others, \"the ultimate collective "
    "control of human destinies,\" as writer H. G. Wells put it. Knowledge becomes power and "
    "power requires a sense of responsibility. In understanding cognitive ability, we must not "
    "elevate discrimination to a science; allowing people to climb the ladder of life only as "
    "far as their cells might suggest. This will need a more sceptical eye on the science. As "
    "technology progresses, we all have a duty to make sure that we shape a future that we "
    "would want to find ourselves in."
)

P1_QS = [
    (46, "What did a recent research paper claim?",
     ["The type of school students attend makes a difference to their future.",
      "Genetic differences between students are far greater than supposed.",
      "The advantages of selective schools are too obvious to ignore.",
      "Students' academic performance is determined by their genes."], "D"),
    (47, "What does the author think of the recent research?",
     ["Its result was questionable.",
      "Its implication was positive.",
      "Its influence was rather negligible.",
      "Its conclusions were enlightening."], "A"),
    (48, "What does the author say about the relationship between DNA and intelligence?",
     ["It is one of scientific certainty.",
      "It is not one of cause and effect.",
      "It is subject to interpretation of statistics.",
      "It is not fully examined by gene scientists."], "B"),
    (49, "What do hereditarians need to do to make their claims convincing?",
     ["Take all relevant factors into account in interpreting their data.",
      "Conduct their research using more sophisticated technology.",
      "Gather gene data from people of all social classes.",
      "Cooperate with social scientists in their research."], "A"),
    (50, "What does the author warn against in the passage?",
     ["Exaggerating the power of technology in shaping the world.",
      "Losing sight of professional ethics in conducting research.",
      "Misunderstanding the findings of human cognition research.",
      "Promoting discrimination in the name of science."], "D"),
]

P2_TEXT = cur["reading"]["careful_reading"]["passages"][1]["text"]
P2_TEXT = P2_TEXT.replace(" There is 六级202年6月7 no reason", " There is no reason")
P2_TEXT = P2_TEXT.replace("since 201o", "since 2010")
P2_TEXT = P2_TEXT.replace("Himayalan", "Himalayan")

P2_QS = [
    (51, "What do we learn from Nicola Sturgeon's speech?",
     ["The UK is set to adjust its policy on taxation.",
      "Tourists will have to pay a tax to visit Scotland.",
      "The UK will take new measures to boost tourism.",
      "Edinburgh contributes most to Scotland's tourism."], "B"),
    (52, "How come the UK has been slow in imposing the tourist tax?",
     ["Its government wants to attract more tourists.",
      "The tax is unlikely to add much to its revenue.",
      "Its ruling party is opposed to taxes and regulation.",
      "It takes time for local governments to reach consensus."], "C"),
    (53, "Both international and domestic visitors in the UK should pay tourist tax so as to",
     ["Elevate its tourism to international standards",
      "Improve the welfare of its maintenance workers",
      "Promote its cultural exchange with other nations",
      "Ease its financial burden of providing local services"], "D"),
    (54, "What does the author say about Western tourists?",
     ["They don't seem to care about the social cost of tourism.",
      "They don't seem to mind paying for additional services.",
      "They deem travel an important part of their life.",
      "They subject the effects of tourism to scrutiny."], "A"),
    (55, "What are UK people's opinions about the levy of tourist tax?",
     ["Supportive.", "Skeptical.", "Divided.", "Unclear."], "C"),
]


def mkq(items):
    return [{"no": n, "stem": s, "options": o, "answer": a} for n, s, o, a in items]


reading = {
    "banked_cloze": {
        "passage": CLOZE_PASSAGE,
        "word_bank": [{"key": k, "word": w} for k, w in WORD_BANK],
        "answers": CLOZE_ANS,
    },
    "paragraph_matching": {
        "paragraphs": cur["reading"]["paragraph_matching"]["paragraphs"],
        "questions": [{"no": n, "statement": s, "answer": a} for n, s, a in STATEMENTS],
    },
    "careful_reading": {
        "passages": [
            {"id": 1, "text": P1_TEXT, "questions": mkq(P1_QS)},
            {"id": 2, "text": P2_TEXT, "questions": mkq(P2_QS)},
        ]
    },
}

keys = {}
for no, sec, opts, ans in LIS:
    keys[str(no)] = ans
for k, v in CLOZE_ANS.items():
    keys[k] = v
for n, s, a in STATEMENTS:
    keys[str(n)] = a
for n, s, o, a in P1_QS:
    keys[str(n)] = a
for n, s, o, a in P2_QS:
    keys[str(n)] = a
keys = {str(i): keys[str(i)] for i in range(1, 56)}

patch = {"listening": listening, "reading": reading, "keys": keys}

out = os.path.join(WORK, "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)

print("written", out)
print("listening qs:", len(listening["questions"]))
print("cloze passage len:", len(CLOZE_PASSAGE))
print("p1 len:", len(P1_TEXT), "p2 len:", len(P2_TEXT))
print("keys count:", len(keys))
