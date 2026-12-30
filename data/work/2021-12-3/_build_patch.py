# -*- coding: utf-8 -*-
"""构造 data/work/2021-12-3/patch.json（整段替换 reading / keys / translation）。"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PAPERS = os.path.join(ROOT, "data", "papers")

# ---------- 选词填空：本套试卷 Section A 注明与第 1/2 套相同 ----------
# 本套自身 raw 无该文章（paper 与 ans 均 OMITTED）。经核实本套(第3套)选用的是
# 第 1 套的「乐观与长寿」那篇（与 2021-12-1 完全一致），故整段复制自 2021-12-1.json，
# 其答案来自 data/raw/2021-12-1_ans.txt 的答案详解（26 B/27 H/28 A/29 L/30 J/31 M/32 C/33 E/34 D/35 O）。
p1 = json.load(open(os.path.join(PAPERS, "2021-12-1.json"), encoding="utf-8"))
cloze = p1["reading"]["banked_cloze"]

# ---------- 段落匹配 ----------
paras = [
    ("A", "The economist J. K. Galbraith once wrote, “Faced with a choice between changing one's mind and proving there is no need to do so, almost everyone gets busy with the proof.”"),
    ("B", "Leo Tolstoy was even bolder. “The most difficult subjects can be explained to the most slow-witted man if he has not formed any idea of them already; but the simplest thing cannot be made clear to the most intelligent man if he is firmly persuaded that he knows already, without a shadow of doubt, what is laid before him.”"),
    ("C", "What's going on here? Why don't facts change our minds? And why would someone continue to believe a false or inaccurate idea anyway? How do such behaviors serve us? Humans need a reasonably accurate view of the world in order to survive. If your model of reality is wildly different from the actual world, then you struggle to take effective actions each day. However, truth and accuracy are not the only things that matter to the human mind. Humans also seem to have a deep desire to belong."),
    ("D", "In Atomic Habits, I wrote, “Humans are herd animals. We want to fit in, to bond with others, and to earn the respect and approval of our peers. Such inclinations are essential to our survival. For most of our evolutionary history, our ancestors lived in tribes. Becoming separated from the tribe—or worse, being cast out—was a death sentence.”"),
    ("E", "Understanding the truth of a situation is important, but so is remaining part of a tribe. While these two desires often work well together, they occasionally come into conflict. In many circumstances, social connection is actually more helpful to your daily life than understanding the truth of a particular fact or idea. The Harvard psychologist Steven Pinker put it this way, “People are embraced or condemned according to their beliefs, so one function of the mind may be to hold beliefs that bring the belief-holder the greatest number of allies, protectors, or disciples (信徒), rather than beliefs that are most likely to be true.”"),
    ("F", "We don't always believe things because they are correct. Sometimes we believe things because they make us look good to the people we care about. I thought Kevin Simler put it well when he wrote, “If a brain anticipates that it will be rewarded for adopting a particular belief, it's perfectly happy to do so, and doesn't much care where the reward comes from—whether it's pragmatic (实用主义的) (better outcomes resulting from better decisions), social (better treatment from one's peers), or some mix of the two.”"),
    ("G", "False beliefs can be useful in a social sense even if they are not useful in a factual sense. For lack of a better phrase, we might call this approach “factually false, but socially accurate.” When we have to choose between the two, people often select friends and family over facts. This insight not only explains why we might hold our tongue at a dinner party or look the other way when our parents say something offensive, but also reveals a better way to change the minds of others."),
    ("H", "Convincing someone to change their mind is really the process of convincing them to change their tribe. If they abandon their beliefs, they run the risk of losing social ties. You can't expect someone to change their mind if you take away their community too. You have to give them somewhere to go. Nobody wants their worldview torn apart if loneliness is the outcome."),
    ("I", "The way to change people's minds is to become friends with them, to integrate them into your tribe, to bring them into your circle. Now, they can change their beliefs without the risk of being abandoned socially."),
    ("J", "Perhaps it is not difference, but distance, that breeds tribalism and hostility. As proximity increases, so does understanding. I am reminded of Abraham Lincoln's quote, “I don't like that man. I must get to know him better.”"),
    ("K", "Facts don't change our minds. Friendship does. Years ago, Ben Casnocha mentioned an idea to me that I haven't been able to shake: The people who are most likely to change our minds are the ones we agree with on 98 percent of topics. If someone you know, like, and trust believes a radical idea, you are more likely to give it merit, weight, or consideration. You already agree with them in most areas of life. Maybe you should change your mind on this one too. But if someone wildly different than you proposes the same radical idea, well, it's easy to dismiss them as nuts."),
    ("L", "One way to visualize this distinction is by mapping beliefs on a spectrum. If you divide this spectrum into 10 units and you find yourself at Position 7, then there is little sense in trying to convince someone at Position 1. The gap is too wide. When you're at Position 7, your time is better spent connecting with people who are at Positions 6 and 8, gradually pulling them in your direction."),
    ("M", "The most heated arguments often occur between people on opposite ends of the spectrum, but the most frequent learning occurs from people who are nearby. The closer you are to someone, the more likely it becomes that the one or two beliefs you don't share will bleed over into your own mind and shape your thinking. The further away an idea is from your current position, the more likely you are to reject it outright. When it comes to changing people's minds, it is very difficult to jump from one side to another. You can't jump down the spectrum. You have to slide down it."),
    ("N", "Any idea that is sufficiently different from your current worldview will feel threatening. And the best place to ponder a threatening idea is in a non-threatening environment. As a result, books are often a better vehicle for transforming beliefs than conversations or debates. In conversation, people have to carefully consider their status and appearance. They want to save face and avoid looking stupid. When confronted with an uncomfortable set of facts, the tendency is often to double down on their current position rather than publicly admit to being wrong. Books resolve this tension. With a book, the conversation takes place inside someone's head and without the risk of being judged by others. It's easier to be open-minded when you aren't feeling defensive."),
    ("O", "There is another reason bad ideas continue to live on, which is that people continue to talk about them. Silence is death for any idea. An idea that is never spoken or written down dies with the person who conceived it. Ideas can only be remembered when they are repeated. They can only be believed when they are repeated. I have already pointed out that people repeat ideas to signal they are part of the same social group. But here's a crucial point most people miss: People also repeat bad ideas when they complain about them. Before you can criticize an idea, you have to reference that idea. You end up repeating the ideas you're hoping people will forget—but, of course, people can't forget them because you keep talking about them. The more you repeat a bad idea, the more likely people are to believe it."),
    ("P", "Let's call this phenomenon Clear's Law of Recurrence: The number of people who believe an idea is directly proportional to the number of times it has been repeated during the last year—even if the idea is false."),
]

# 答案来自 data/raw/2021-12-3_ans.txt 的答案详解（36 D/37 G/38 M/39 F/40 N/41 E/42 I/43 C/44 O/45 H）
match_answers = {36: "D", 37: "G", 38: "M", 39: "F", 40: "N",
                 41: "E", 42: "I", 43: "C", 44: "O", 45: "H"}

statements = {
    36: "According to the author, humans can hardly survive if separated from their community.",
    37: "People often accept false beliefs because they prioritize social bonds rather than facts.",
    38: "Most often people learn from those close to them.",
    39: "Sometimes people adopt certain beliefs in order to leave a favorable impression on those dear to them.",
    40: "Compared with face-to-face communication, books often provide a better medium for changing people's beliefs.",
    41: "On many occasions in daily life, people benefit more from their social bonds than from knowing the truth.",
    42: "If you want to change somebody's beliefs, you should first establish social connection with them.",
    43: "Humans cannot survive without a fair knowledge of the actual world.",
    44: "Repetition of bad ideas increases their chances of being accepted.",
    45: "Nobody is willing to give up their beliefs at the risk of getting isolated.",
}

paragraph_matching = {
    "paragraphs": [{"label": l, "text": t} for l, t in paras],
    "questions": [{"no": n, "statement": statements[n], "answer": match_answers[n]} for n in range(36, 46)],
}

# ---------- 仔细阅读 ----------
p1_text = (
    "The subject of automation and its role in our economy has taken hold in American public discourse. "
    "Technology broadly and automation specifically are dramatically reshaping the way we work. And we need to have a plan for what's still to come.\n"
    "We don't have to look further than our own communities to see the devastating impact of automation. "
    "From automated warehouses to cashierless grocery stores to neighborhood libraries that offer self-checkout lanes instead of employing real people—automation is increasingly replacing jobs and leaving too few good new jobs behind.\n"
    "The statistics in manufacturing are staggering. Despite the widespread fears about trade, a recent report showed that just 13 percent of jobs lost in manufacturing are due to trade—the rest of the losses have been due to advances in technology.\n"
    "That is why more people are criticizing the ever-increasing role of technology in our economy. Our country is manufacturing more than ever before, but we are doing it with fewer workers. "
    "However, it's not just factories that are seeing losses—software and information technology are also having a dramatic impact on jobs most people think are secure from the forces of a rapidly-changing economy. "
    "Something transformative is happening in America that is having an adverse effect on American families. Whether policymakers and politicians admit it or not, workers have made clear their feelings about their economic insecurity and desire to keep good jobs in America.\n"
    "So why are people so insistent on ignoring the perils of automation? They are failing to look ahead at a time when planning for the future is more important than ever. "
    "Resisting automation is futile: it is as inevitable as industrialization was before it. I sincerely hope that those who assert that automation will make us more effective and pave the way for new occupations are right, "
    "but the reality of automation's detrimental effects on workers makes me skeptical. No one can currently say where the new jobs are coming from or when, and any sensible company or country should prepare for all alternatives.\n"
    "I'm not overstating the danger: look at what's happened to the labor force. According to economic research, one in six working-age men, 25-54, doesn't have a job. "
    "Fifty years ago, nearly 100 percent of men that age were working. Women's labor force participation, meanwhile, has slipped back to the level it was at in the late 1980s.\n"
    "American families and prominent business leaders are aware that there's a big problem with automation. The value of a college degree is diminishing, and our upward mobility is declining. "
    "If we want an economy that allows everyone to be economically secure, we need to start thinking about how we can rightfully address automation."
)

p2_text = (
    "Look at the people around you. Some are passive, others more aggressive. Some work best alone, others crave companionship. "
    "We easily recognize that there is great variation among the individuals who live near us. Yet, when we speak of people from elsewhere, we seem to inevitably characterize them based on their country of origin.\n"
    "Statistics specialists, when they speak of national averages, often make the same mistake. Newly published research shows how erroneous such overviews are. "
    "Three researchers analyzed decades of values-based surveys and found that only between 16% and 21% of the variation in cultural values could be explained by differences between countries. "
    "In other words, the vast majority of what makes us culturally distinct from one another has nothing to do with our homeland.\n"
    "To determine what factors really are associated with culture, the authors combined data from 558 prior surveys that each measured one or more of Hofstede's cultural dimensions. "
    "These are traits, such as individualism and masculinity, that describe work-related cultural values. (They are not a measure of visible cultural traits, such as food or dress.) "
    "Though the validity of Hofstede's dimensions has been questioned, they have the singular benefit of having been in use for decades, which allows for historical and international comparisons.\n"
    "The researchers found that both demographic factors, such as age, and environmental factors, such as long-term unemployment rates, were more correlated with cultural values than nationality. "
    "Occupation and social economic status were the most strongly correlated, suggesting that our values are more economically driven than we usually give them credit for.\n"
    "The evidence implies that people with similar jobs and incomes are more culturally alike, regardless of where they live. "
    "Vas Taras, the lead author of the study, puts it this way: “Tell me how much you make and I will make a pretty accurate prediction about your cultural values. Tell me what your nationality is and I probably will make a wrong prediction.”\n"
    "Taras says our erroneous belief that countries are cultures has caused businesses to teach their employees useless or even harmful ways of interacting with their international peers. "
    "Chinese and American lawyers might be trained to interact based on the assumption that the Chinese person is less individualistic, even though their similar social economic situations make it probable they are actually quite alike in that regard.\n"
    "The country, as the unit of authority, is often a convenient way of generalizing about a population. However, our focus on countries can mask broad variations within them. "
    "In the majority of cases we would be better off identifying people by the factors that constrain their lives, like income, rather than by the lines surrounding them on a map."
)

q1 = [
    (46, "What can we observe from the author's description of our communities?",
     ["The growing passion for automation.",
      "The shift from manual jobs to IT ones.",
      "Their changing views on employment.",
      "Their fading employment opportunities."], "D"),
    (47, "What do we learn from a recent report?",
     ["The manufacturing sector is declining at a fast rate.",
      "The concerns about the effect of trade are exaggerated.",
      "The fears about trade have been spreading far and wide.",
      "The impact of trade on employment has been staggering."], "B"),
    (48, "What does the passage tell us about American workers in an era of transformation?",
     ["They feel ignored by politicians.",
      "They feel increasingly vulnerable.",
      "They keep adapting to the changes.",
      "They keep complaining but to no avail."], "B"),
    (49, "What does the author think of automation?",
     ["It will have the same impact as industrialization.",
      "It provides sensible companies with alternatives.",
      "Its alleged positive effects are doubtful.",
      "Its detrimental effects are unavoidable."], "C"),
    (50, "What should we attach importance to when dealing with automation?",
     ["College graduates' job prospects.",
      "Women's access to employment.",
      "People's economic security.",
      "People's social mobility."], "C"),
]

q2 = [
    (51, "What error do experts often make when describing people from other places?",
     ["They tend to overly rely on nationality.",
      "They often exaggerate their differences.",
      "They often misunderstand their cultures.",
      "They tend to dwell on national averages."], "A"),
    (52, "What do we learn about Hofstede's cultural dimensions?",
     ["They are useful in comparing cultural values across time and space.",
      "They have brought unusual benefits to people of different cultures.",
      "They are widely used to identify people's individual traits.",
      "They provide valuable questions for researchers to study."], "A"),
    (53, "What did researchers find about previous studies on factors determining people's values?",
     ["Environmental factors were prioritized over other factors.",
      "An individual's financial status was often underestimated.",
      "Too much emphasis had been placed on one's occupation.",
      "The impact of social progress on one's values was ignored."], "B"),
    (54, "What is the impact on employees when cultures are identified with countries?",
     ["They may fail to see the cultural biases of their business partners.",
      "They may fail to attach sufficient importance to cultural diversity.",
      "They may not be taught how to properly interact with overseas partners.",
      "They may not be able to learn the legal procedures for business transactions."], "C"),
    (55, "What does the author suggest at the end of the passage?",
     ["There is sufficient reason to generalize about a country's population.",
      "The majority of people are still constrained by their national identity.",
      "It is arguable that the country should be regarded as the unit of authority.",
      "Nationality is less useful than socio-economic status as an indicator of one's values."], "D"),
]

careful = {"passages": [
    {"id": 1, "text": p1_text,
     "questions": [{"no": n, "stem": s, "options": o, "answer": a} for n, s, o, a in q1]},
    {"id": 2, "text": p2_text,
     "questions": [{"no": n, "stem": s, "options": o, "answer": a} for n, s, o, a in q2]},
]}

# ---------- keys ----------
keys = {}
for n in range(26, 36):
    keys[str(n)] = cloze["answers"][str(n)]
for n in range(36, 46):
    keys[str(n)] = match_answers[n]
for grp in (q1, q2):
    for n, s, o, a in grp:
        keys[str(n)] = a

# ---------- translation（原文 OCR 缺句，用答案册参考译文与卷面可核内容补齐）----------
source_zh = (
    "井冈山地处湖南、江西两省交界处，因其辉煌的革命历史被誉为“中国革命红色摇篮”。"
    "1927年10月，毛泽东、朱德等老一辈革命家率领中国工农红军来到这里，开展了艰苦卓绝的斗争，"
    "创建了第一个农村革命根据地，点燃了中国革命的星星之火，"
    "开辟了“农村包围（besiege）城市，武装夺取政权”这一具有中国特色的革命道路，中国革命从这里迈向胜利。"
    "井冈山现有100多处革命旧址，成为一个“没有围墙的革命历史博物馆”，是爱国主义和革命传统教育的重要基地。"
)

patch = {
    "reading": {
        "banked_cloze": cloze,
        "paragraph_matching": paragraph_matching,
        "careful_reading": careful,
    },
    "keys": keys,
    "translation": {"source_zh": source_zh},
}

out = os.path.join(ROOT, "data", "work", "2021-12-3", "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("wrote", out)
print("cloze len", len(cloze["passage"]), "answers", cloze["answers"])
print("paras", len(paragraph_matching["paragraphs"]), "min len", min(len(t) for _, t in paras))
print("p1 len", len(p1_text), "p2 len", len(p2_text))
print("keys 26-55:", "".join(keys[str(i)] for i in range(26, 56)))
print("zh len", len(source_zh))
