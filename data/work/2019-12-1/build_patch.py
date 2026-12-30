# -*- coding: utf-8 -*-
"""构造 2019-12-1 的 patch.json（matching 段落 + 匹配题答案 + careful Q48/选项补全 + keys 36~45）。"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PAPER = os.path.join(ROOT, "data", "papers", "2019-12-1.json")
PATCH = os.path.join(ROOT, "data", "work", "2019-12-1", "patch.json")

paper = json.load(open(PAPER, encoding="utf-8"))

# ---------- 1. paragraph matching ----------
paras_raw = [
    ("A", "Though he didn't come from a farming family, from a young age Tim Joseph was fascinated by the idea of living off the land. Reading magazines like The Stockman Grass Farmer and Graze, he got hooked on the idea of grass-fed agriculture. The idea that all energy and wealth comes from the sun really intrigued him. He thought the shorter the distance between the sun and the end product, the higher the profit to the farmer."),
    ("B", "Joseph wanted to put this theory to the test. In 2009, he and his wife Laura launched Maple Hill Creamery, an organic, all grass-fed yogurt company in northern New York. He quickly learned what the market has demonstrated: Demand for grass-fed products currently exceeds supply. Grass-fed beef is enjoying a 25-30% annual growth rate. Sales of grass-fed yogurt and kefir（发酵乳饮品）on the other hand, have in the last year increased by over 38%. This is in comparison with a drop of just under 1% in the total yogurt and kefir market, according to natural and organic market research company SPINS. Joseph's top priority became getting his hands on enough grass-fed milk to keep customers satisfied, since his own 64-cow herd wasn't going to suffice."),
    ("C", "His first partnership was with Paul and Phyllis Amburgh, owners of the Dharma Lea ying milk from their own 85-head herd, they began to help other farmers in the area convert from conventional to certified organic and grass-fed in order to enter the Maple Hill supply chain. Since 2010, the couple has helped 125 small dairy farms convert to grass-fed, with more than 80% of those farms coming on board during the last two years."),
    ("D", "All this conversion has helped Maple Hill grow 40-50% every year since it began, with no end in sight. Joseph has learned that a farmer has to have a certain mindset to successfully convert. But convincing open-minded dairy people is actually not that hard, when you look at the economics. Grass-fed milk can fetch up to 2.5 times the price of conventional milk. Another factor is the squeeze that conventional dairy farmers have felt as the price of grain they feed their cows has gone up, tightening their profit margins. By replacing expensive grain feed with regenerative management practices, grass-fed farmers are insulated from jumps in the price of feed. These practices include grazing animals on grasses grown from the pastureland's natural seed bunk, and fertilized by the cows' own fertilizer."),
    ("E", "Champions of this type of regenerative grazing also point to its animal welfare, climate and health benefits: Grass-fed animals live longer out of confinement. Grazing herds stimulate microbial(微生物的)activity in the soil, helping to capture water and separate carbon. And grass-fed dairy and meat have been shown to be higher in certain nutrients and healthy fats."),
    ("F", "In the grass-fed system, farmers are also not subject to the wildly fluctuating milk prices of the international commodity market. The unpredictability of global demand and the lag-time it takes to add more cows to a herd to meet demand can result in events like the recent cheese surplus. Going grass-fed is a safe refuge, a way for family-scale farms to stay viable. Usually a farmer will get to the point where financially, what they're doing is not working. That's when they call Maple Hill. If the farm is well managed and has enough land, and the desire to convert is sincere, a relationship can begin. Through regular regional educational meetings, a large annual meeting, individual farm visits and thousands of phone calls, the Amburghs pass on the principles of pasture management. Maple Hill signs a contract pledging to buy the farmer's milk at a guaranteed base price, plus quality premiums and incentives for higher protein, butter-fat and other solids."),
    ("G", "While Maple Hill's conversion program is unusually hands-on and comprehensive, it's just one of a growing number of businesses committed to slowly changing the way Ameri-piece of the company's culture. Last summer, Massachusetts grass-fed beef advocate John Smith launched Big Picture Beef, a network of small grass-fed beef farms in New England and New York that is projected to bring to market 2, 500 head of cattle from 125 producers this year. Early indications are that Smith will have no shortage of farm members. Since he began to informally announce the network at farming conferences and on social media, he's received a steady stream of inquiries from interested farmers."),
    ("H", "Smith says he'll provide services ranging from formal seminars to on-farm workshops on holistic(整体的)management, to one-on-one hand-holding and an almost 24/7 phone hotline for farmers who are converting. In exchange, he guarantees an above-market price for each animal and a calf-to-customer electronic ear tag ID system like that used in the European Union."),
    ("I", "Though advocates portray grass-fed products as a win-win situation for all, they do have downsides. Price, for one, is an issue. Joseph says his products are priced 10-20% above organic versions, but depending on the product chosen, compared to non-organic conventional yogurt, consumers could pay a premium of 30-50% or more for grass-fed. As for the meat, Smith says his grass-fed hamburger will be priced 20-25% over the conventional alternative. But a look at the prices on online grocer Fresh Direct suggests a grass-fed premium of anywhere from 35-60%."),
    ("J", "And not every farmer has the option of going grass-fed. For both beef and dairy production, it requires, at least in the beginning, more pastureland. Grass-fed beef production tends to be more labor-intensive as well. But Smith counters that if you factor in the hidden cost of government corn subsidies, environment degradation, and decreased human heath and animal welfare, grass-fed is the more cost-effective model. \u201cThe sun provides the lowest cost of production and the cheapest meat,\u201d he says."),
    ("K", "Another grass-fed booster spurring farmers to convert is EPIC, which makes meat-based protein bars. Founders Taylor Collins and his wife, Katie Forrest, used to be endurance athletes; now they're advocates of grass-fed meat. Soon after launching EPIC's most successful productthe Bison Bacon Cranberry Bar-Collins and Forrest found they'd exhausted their sources for bison (北美野牛)raised exclusively on pasture. When they started researching the supply chain, they learned that only 2-3% of all bison is actually grass-fed. The rest is feed-lot confined and fed grain and corn."),
    ("L", "But after General Mills bought EPIC in 2016, Collins and Forrest suddenly had the resources they needed to expand their supply chain. So the company teamed up with Wisconsin-based rancher Northstar Bison. EPIC fronted the money for the purchase of $2.5 million worth of young bison that will be raised according to its grass-fed protocols, with a guaranteed purchase price. The message to young people who might not otherwise be able to afford to break into the business is, \u201cYou can purchase this $3 million piece of land here, blood into the old, conventional farming ecosystem, which is really cool to see,\u201d Collins explains."),
]
paragraphs = [{"label": lb, "text": tx} for lb, tx in paras_raw]

# 答案来自 data/raw/2019-12-1_ans.txt（Section B 解析 36~45）
matching_ans = {36: "F", 37: "C", 38: "J", 39: "D", 40: "G",
                41: "A", 42: "I", 43: "E", 44: "B", 45: "K"}

pm = paper["reading"]["paragraph_matching"]
for q in pm["questions"]:
    q["answer"] = matching_ans[q["no"]]
pm["paragraphs"] = paragraphs
pm["questions"] = sorted(pm["questions"], key=lambda x: x["no"])

# ---------- 2. careful reading ----------
cr = paper["reading"]["careful_reading"]
p1, p2 = cr["passages"][0], cr["passages"][1]

# Q48 题干在 raw OCR 中丢失；据答案册中文“作者认为什么可以帮助建立社区精神？”还原为原英文题干
q48 = {
    "no": 48,
    "stem": "What does the author suggest can help build community spirit?",
    "options": [
        "Events aiming to improve community services.",
        "Activities that help to fuel students' ingenuity.",
        "Events that require mutual understanding.",
        "Activities involving all students on campus.",
    ],
    "answer": "D",  # 答案册：【答案】D
}
q1 = {q["no"]: q for q in p1["questions"]}
q1[46]["options"][3] = "Encourage students to be ambitious and help them to achieve their goals."
q1[48] = q48
p1["questions"] = [q1[n] for n in (46, 47, 48, 49, 50)]

q2 = {q["no"]: q for q in p2["questions"]}
q2[53]["options"][2] = "They feed primarily on only a few kinds of krill in the Antarctic Polar Front."
q2[55]["options"][3] = "Only a few of its islands can serve as huge breeding grounds for king penguins."
p2["questions"] = [q2[n] for n in (51, 52, 53, 54, 55)]

patch = {
    "reading": {
        "paragraph_matching": pm,
        "careful_reading": cr,
    },
    "keys": {},
}
keys = dict(paper["keys"])
for n, a in matching_ans.items():
    keys[str(n)] = a
patch["keys"] = keys

with open(PATCH, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)

print("patch written:", PATCH)
print("paragraphs:", len(paragraphs), "min len:", min(len(p["text"]) for p in paragraphs))
print("keys 36-45:", {str(i): keys[str(i)] for i in range(36, 46)})
print("p1 questions:", [q["no"] for q in p1["questions"]])
print("p2 questions:", [q["no"] for q in p2["questions"]])
