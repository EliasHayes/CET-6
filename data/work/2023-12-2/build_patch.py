# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'D:\allproject\trae\CET-6'
PAPER = os.path.join(ROOT, 'data', 'papers', '2023-12-2.json')
OUT = os.path.join(ROOT, 'data', 'work', '2023-12-2', 'patch.json')

paper = json.load(open(PAPER, encoding='utf-8'))

# ---------------- listening ----------------
ANS_L = {1: 'D', 2: 'A', 3: 'D', 4: 'B', 5: 'B', 6: 'C', 7: 'A', 8: 'C',
         9: 'B', 10: 'D', 11: 'D', 12: 'B', 13: 'C', 14: 'C', 15: 'A',
         16: 'A', 17: 'C', 18: 'D', 19: 'B', 20: 'A', 21: 'D',
         22: 'A', 23: 'B', 24: 'C', 25: 'D'}

qs = paper['listening']['questions']
for q in qs:
    q['answer'] = ANS_L[q['no']]

by_no = {q['no']: q for q in qs}

# Q14: 选项 3/4 被 OCR 粘连
by_no[14]['options'] = [
    'To study the consequences of high tides on flooded areas.',
    'To teach local citizens how to collect data of incoming floods.',
    'To forecast rapid floods in real time.',
    'To classify the flooding data processed.',
]
# Q19: 选项 B 在试卷 OCR 中缺失，按答案册选项译文与讲座原文措辞补齐
by_no[19]['options'] = [
    'More and more people attach importance to protecting endangered animals.',
    'An increasing number of people give priority to animal welfare when buying clothes.',
    'An increasing number of people demand to free animals being kept in cages.',
    'An increasing number of people follow the latest trend of becoming vegetarians.',
]
# Q25: 选项 D 尾部混入下一部分标题
by_no[25]['options'][3] = 'Paying attention to negative information.'

# ---------------- banked cloze ----------------
CLOZE_PASSAGE = (
    "Our brains respond to language expressing facts differently than they do to words conveying "
    "possibility, scientists at New York University have recently found. Their work offers new insights "
    "into the impact word choice has on how we ___26___ between statements expressing what is real "
    "versus what is information all the time. Some of this is ___27___, as is the case with deceptive "
    "advertisements, but the problem is ___28___ by individuals who believe they are sharing correct "
    "information. Thus, it is more important than ever to separate the factual from the possible or "
    "merely ___29___ in how we communicate. This is especially true as the study makes clear that "
    "information presented as fact ___30___ special responses in our brains, which are distinct from "
    "when we process the same content with clear indicators of ___31___. In their new study, the "
    "scientists intended to ___32___ how the brain computes possibilities as expressed by words such "
    "as \u201cmay,\u201d \u201cmight,\u201d and \u201cif\u201d. The researchers compared brain responses to statements "
    "expressing actual ___33___ and those expressing possibility. \u201cThere is a monster under my bed\u201d "
    "exemplifies a like \u201cThere might be a monster under my bed,\u201d or \u201cIf it rains, I will stay home.\u201d "
    "The results of the study powerfully ___34___ and showing more engagement with factual phrases "
    "compared to those communicating possibility. Thus, facts rule when it comes to the brain. Brain "
    "regions involved in processing ___35___ rapidly distinguish facts from possibilities. Further, "
    "these regions respond in a much more robust fashion to factual statements."
)
CLOZE_ANS = {'26': 'E', '27': 'D', '28': 'B', '29': 'M', '30': 'G',
             '31': 'O', '32': 'C', '33': 'L', '34': 'A', '35': 'F'}

# ---------------- paragraph matching ----------------
PARAS = [
    ("A", "Most visitors come to Cape Canaveral, on the northeast coast of Florida, for the tourist attractions. It's home to the second-busiest cruise ship port in the world and is a gateway to the cosmos. Nearly 1.5 million visitors flock here every year to watch rockets, spacecraft, and satellites blast off into the solar system from Kennedy Space Center Visitor Complex. Nearly 64 kilometers of undeveloped beach and 648 square kilometers of protected refuge fan out from the cape's sandy shores."),
    ("B", "Yet some of Cape Canaveral's most legendary attractions lie unseen, wedged under the sea's surface in mud and sand, for this part of the world has a reputation as a deadly ship trap. Over the centuries, dozens of majestic Old World sailing ships smashed and sank on this irregular stretch of windy Florida coast. They were vessels built for war and commerce, crossing the globe carrying everything from coins to cannons, boxes of silver and gold, chests of jewels and porcelain, and pearls from the Caribbean."),
    ("C", "Cape Canaveral contains one of the greatest concentrations of colonial shipwrecks in the world. In recent years, advances in radar, diving, detection equipment, computers, and GPs have transformed the hunt. The naked eye might see a pile of rocks, but technology can reveal the precious artifacts (\u4eba\u5de5\u5236\u54c1) that lie hidden on the ocean floor."),
    ("D", "As technology renders the seabed more accessible, the hunt for treasure-filled ships has drawn a fresh tide of salvors \uff08\u6253\u635e\u4eba\u5458\uff09 and their investors\u2014as well as marine archaeologists \uff08\u8003\u53e4\u5b66\u5bb6)wanting to bring to light the lost relics. But of late, when salvors have found vessels, their rights have been challenged in court. The big question: who should have control of these treasures?"),
    ("E", "High-stakes fights over shipwrecks pit archaeologists against treasure hunters in a vicious cycle of accusations. Archaeologists regard themselves as protectors of history, and they see salvors as careless destroyers. Salvors feel they do the hard work of searching for ships, only to have them Aside from the salvors, their investors, and the maritime archaeologists who serve as expert witnesses, the battles sweep in local and international governments and organizations like UNESCO that work to protect under-water heritage. The court cases that ensue stretch on for years. Are finders keepers, or do the ships belong to the countries that made them and sent them sailing centuries ago? Where once salvors and archaeologists worked side by side, now they belong to opposing, and equally contemptuous, tribes."),
    ("F", "Nearly three million vessels lie wrecked on the Earth's ocean floor-from old canoes to the Titanic- and likely less than one percent have been explored. Somelike an ancient Roman ship found off Antikythera, Greece, dated between 70 and 60 BC and carrying astonishingly sophisticated gears and dials for navigating by the sun-are critical to a new understanding of our past. No wonder there is an eternal stirring among everybody from salvors to scholars to find them."),
    ("G", "In May 2016, a salvor named Bobby Pritchett, president of Global Marine Exploration (GME) in Tampa, Florida, announced that he had discovered scattered remains of a ship buried a kilometer off Cape Canaveral. Over the prior three years, he and his crew had obtained 14 state permits to survey a nearly 260-square-kilometer area off the cape; they worked 250 days a year, backed by investor funds of, he claims, Us $4 million. It was hard work. Crew members were up at dawn, dragging sensors any kind. Using computer technology, Pritchett and his crew created intricate, color-coded maps marked with the GPS coordinates of thousands of finds, all invisible under a meter of sand."),
    ("H", "One day in 2015, the magnetometer (\u78c1 \u529b \u8ba1) picked up metal that turned out to be an iron cannon; when the divers blew the sand away, they also discovered a more precious bronze cannon with markings indicating French royalty and, not far off, a famous marble column carved with the coat of arms of France, known from historical paintings. The discovery was cause for celebration. The artifacts indicated the divers had likely found the wreck of La Trinite, a 16th-century French vessel that had been at the center of a bloody battle between France and Spain that changed the fate of the United States of America."),
    ("I", "And then the legal storm began, with GME and Pritchett pitted against Florida and France. The Sunken Military Craft Act of 2004, a US federal act, protects any vessel that was on a military mission, allowing the originating country to claim their ship even centuries later. In 2018, two long years after Pritchett's discovery, the federal district court ruled in favor of France. For Pritchett, the decision was devastating. Millions of dollars of investor funding and years of labor were lost."),
    ("J", "But this is far from the first time a salvor has lost all rights to a discovery. In 2012, for instance, Spain won a five-year legal battle against Odyssey Marine Exploration, which had hauled 594,000 gold and silver coins from a Spanish wreck off the coast of Portugal across the Atlantic to the United States. \"Treasure hunters can be naive,' says attorney David Concannon, who has had several maritime archaeologists as clients and represented two sides in the battles over the Titanic for 20 years. \"Many treasure hunters don't understand they are going to have to fight for their rights against a government that has an endless supply of money for legal battles that treasure hunters are likely to lose\""),
    ("K", "Putting an inflated price on artifacts rather than viewing them as cultural and historical treasures that transcend any price is what irritates many archaeologists. For the archaeologist, everything in a wreck matters-hair, fabric, a fragment of a newspaper,rat bones-all things speak volumes. Archaeologists don't want artifacts ending up in a private collection instead of taking humanity on a journey of understanding."),
    ("L", "George Bass is one of the pioneers of under. water archaeology, and a researcher at Texas A&M University. He has testified in court against treasure hunters, but says archaeology is not without its own serious problems. He believes archaeologists need to do a better job themselves instead of routinely criticizing treasure hunters. \"Archaeology has a terrible reputation for not publishing enough on its excavations (\u53d1\u6398) and finds,\" he says. Gathering data, unearthing and meticulously preserving and examining finds, verifying identity and origin, piecing together the larger story, and writing and publishing a comprehensive paper or book can take decades. A bit cynically, Bass describes colleagues who never published because they waited so long they became ill or died. Who is more at fault, Bass asks, the professional archaeologist who carefully excavates a site and never publishes on it or the treasure hunter who locates a submerged wreck, salvages part, conserves part, and publishes a book on the operation?"),
    ("M", "Prichett concedes that his find deserves careful excavation and preservation. \"I think what I found should go in a museum,\" he says. \"But I also think I should get paid for what I found.\"' Indeed, it's a bit of a mystery why governments, archaeologists, and treasure hunters can't work together-and why salvors aren't at least given a substantial finder's fee before the original owner takes possession of the vessel and its artifacts."),
]

old_stmts = {q['no']: q['statement'] for q in paper['reading']['paragraph_matching']['questions']}
STMT = [
    (36, old_stmts[36], 'F'),
    (37, old_stmts[37], 'B'),
    (38, old_stmts[38], 'I'),
    (39, old_stmts[39], 'D'),
    (40, "Pritchett claims he got support of millions of dollars from investors for his shipwreck exploration.", 'G'),
    (41, old_stmts[41], 'L'),
    (42, old_stmts[42], 'C'),
    (43, old_stmts[43], 'J'),
    (44, old_stmts[44], 'E'),
    (45, old_stmts[45], 'K'),
]

# ---------------- careful reading ----------------
ANS_C = {46: 'C', 47: 'C', 48: 'D', 49: 'B', 50: 'A',
         51: 'D', 52: 'D', 53: 'C', 54: 'B', 55: 'D'}
careful = paper['reading']['careful_reading']
for ps in careful['passages']:
    for q in ps['questions']:
        q['answer'] = ANS_C[q['no']]
        if q['no'] == 55:
            q['options'] = [
                'It is characteristic of humans to be competitive.',
                'Americans are uniquely opposed to cooperation.',
                'Competition is relatively moreprevalent in Western societies.',
                "People's attitude towards competition is actually culture-bound",
            ]

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = ANS_L[n]
for n in range(26, 36):
    keys[str(n)] = CLOZE_ANS[str(n)]
for no, _, a in STMT:
    keys[str(no)] = a
for n in range(46, 56):
    keys[str(n)] = ANS_C[n]

# ---------------- writing prompt clean ----------------
writing = dict(paper['writing'])
writing['prompt'] = writing['prompt'].replace(' Part II', '').strip()

patch = {
    'listening': {'has_audio': True, 'audio': paper['listening'].get('audio', ''), 'questions': qs},
    'reading': {
        'banked_cloze': {
            'passage': CLOZE_PASSAGE,
            'word_bank': paper['reading']['banked_cloze']['word_bank'],
            'answers': CLOZE_ANS,
        },
        'paragraph_matching': {
            'paragraphs': [{'label': l, 'text': t} for l, t in PARAS],
            'questions': [{'no': no, 'statement': s, 'answer': a} for no, s, a in STMT],
        },
        'careful_reading': careful,
    },
    'writing': writing,
    'keys': keys,
}

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('written', OUT)
print('cloze len', len(CLOZE_PASSAGE))
import re
print('blanks', re.findall(r'___(\d+)___', CLOZE_PASSAGE))
print('nkeys', len(keys))
