# -*- coding: utf-8 -*-
"""生成 6 套「写作翻译卷」JSON（听力/阅读与另一套完全共享，只收写作与翻译）。"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")

W = "Directions: For this part, you are allowed 30 minutes to write an essay that begins with the sentence "
W2 = " You can make comments, cite examples or use your personal experiences to develop your essay. You should write at least 150 words but no more than 200 words."

DATA = [
    dict(pid="2020-09-3", year=2020, month=9, set=3, title="2020年9月 第3套（写作翻译卷）", shared_with="2020-09-2",
         shared_note="本套除写作和翻译题目外，其余题目与第2套（2020-09-2）完全相同，故未重复收录。",
         prompt='Directions: For this part, you are allowed 30 minutes to write an essay on the saying "Beauty of the soul is the essential beauty." You should write at least 150 words but no more than 200 words.',
         opening="",
         zh="《红楼梦》(Dream of the Red Chamber)是18世纪曹雪芹创作的一部小说。曹雪芹基于自己痛苦的个人经历，讲述了贾宝玉和林黛玉之间的悲剧性爱情故事。书中有大约30个主要人物和400多个次要人物，每个人物都刻画得栩栩如生，具有鲜明的个性。小说详尽地描述了四个贵族世家兴衰的历程，反映了封建社会隐藏的种种危机和错综复杂的社会冲突。\n《红楼梦》融合了现实主义和浪漫主义，具有很强的艺术感染力。它被普遍认为是中国最伟大的小说，也是世界上最伟大的文学创作之一。"),
    dict(pid="2022-06-3", year=2022, month=6, set=3, title="2022年6月 第3套（写作翻译卷）", shared_with="2022-06-1",
         shared_note="2022年6月六级全国只考了一套听力（与第1套内容完全一样，仅顺序不同）和两套阅读（与前两套内容完全一样，仅顺序不同）；本套仅含写作与翻译题目。",
         prompt=W + '"Nowadays more and more people take delight in offering help to the needy."' + W2,
         opening="Nowadays more and more people take delight in offering help to the needy.",
         zh="赵州桥建于隋朝，公元605年左右，长50.82米，宽9.6米，跨度37.37米。天才建筑师李春设计并监督了桥的建设。赵州桥结构新颖、造型优美。桥有一个大拱，在大拱的两端有两个小拱，帮助排泄洪水、减轻桥梁重量并节省石材。建成以来，该桥经受了多次洪水和地震，但其主体结构仍然完好无损，至今仍在使用。赵州桥是世界桥梁建筑史上的一次创举，是中国古代文明史上的一项杰出成就。类似设计的桥梁直到14世纪才在欧洲出现，比赵州桥晚了700多年。"),
    dict(pid="2022-09-2", year=2022, month=9, set=2, title="2022年9月 第2套（写作翻译卷）", shared_with="2022-09-1",
         shared_note="2022年9月六级仅考了1套听力和1套阅读，本套试卷的听力和阅读部分与第1套（2022-09-1）完全相同，故未重复列出。",
         prompt=W + '"Today more and more people begin to realize the pleasures and joys of real-world social interaction."' + W2,
         opening="Today more and more people begin to realize the pleasures and joys of real-world social interaction.",
         zh="自古以来，印章在中国就是身份的凭证和权力的象征。印章不仅具有实用性，而且也是一种艺术形式，是一门集书法与雕刻于一体的古老艺术，经常被看作与书画并列的独立艺术品。印章从材料的选择、制作的工艺到字体的设计，都具有极其丰富的美学表现。其他国家的艺术家通常在其绘画作品上签名，而中国艺术家则往往在其书画作品上盖上印章代替签名。这样，印章也就成为作品的组成部分，是体现作品独特性的一种方式。"),
    dict(pid="2022-09-3", year=2022, month=9, set=3, title="2022年9月 第3套（写作翻译卷）", shared_with="2022-09-1",
         shared_note="2022年9月六级仅考了1套听力和1套阅读，本套试卷的听力和阅读部分与第1套（2022-09-1）完全相同，故未重复列出。",
         prompt=W + '"It is now widely accepted that mutual trust and openness is the key to promoting cooperation."' + W2,
         opening="It is now widely accepted that mutual trust and openness is the key to promoting cooperation.",
         zh="中央电视台总部大楼位于北京市朝阳区，总建筑面积约55万平方米。主楼由两座塔楼组成，因其独特的造型，成为这座城市的一个热门景点，每天都吸引众多游客前来参观。大楼的创新结构是中外建筑师长期合作的成果，不仅体现了环保意识，而且大大节约了建筑材料。中央电视台总部设有一条穿过大楼的专用通道，向公众展示各个工作室以及中央电视台的历史。在那里，参观者还可以看到故宫和北京其他地方的壮观景色。"),
    dict(pid="2023-03-2", year=2023, month=3, set=2, title="2023年3月 第2套（写作翻译卷）", shared_with="2023-03-1",
         shared_note="2023年3月六级全国只考了一套听力和一套阅读，本套试卷的听力与阅读部分与第1套（2023-03-1）内容完全一样，只是顺序不同，故未重复列出。",
         prompt=W + '"People are now increasingly aware of the challenges in making a decision when faced with too many choices."' + W2,
         opening="People are now increasingly aware of the challenges in making a decision when faced with too many choices.",
         zh="郑和是中国历史上最杰出的航海家，在航海、外交、军事等诸多领域都表现出非凡的智慧和卓越的才能。他曾七次率领庞大的船队远航，访问了西太平洋和印度洋的许多国家和地区，加深了中国同东南亚、东非的相互了解。郑和下西洋对中外的经济和文化交流起到了十分积极的推进作用，也为维护区域和平做出了巨大贡献。为了永远铭记郑和及其丰功伟绩，7月11日，即郑和首次率船队远航启程的日子，被定为中国的航海节。"),
    dict(pid="2023-03-3", year=2023, month=3, set=3, title="2023年3月 第3套（写作翻译卷）", shared_with="2023-03-1",
         shared_note="2023年3月六级全国只考了一套听力和一套阅读，本套试卷的听力与阅读部分与第1套（2023-03-1）内容完全一样，只是顺序不同，故未重复列出。",
         prompt=W + '"People are now increasingly aware of the \'digital gap\' or challenges the elderly face in a digital world."' + W2,
         opening="People are now increasingly aware of the 'digital gap' or challenges the elderly face in a digital world.",
         zh="张骞(Zhang Qian)是中国第一个伟大的探险家。他不畏艰险，克服重重困难，两次出使西域，开通了中国同西亚和欧洲的通商关系，将中国的丝和丝织品运往西亚和欧洲，开拓了历史上著名的“丝绸之路”。同时，他又将西域的风土人情、地理文化以及特有物种等介绍到中原，极大地开阔了人们的视野。\n正如历史学家所指出的那样，如果没有张骞出使西域，就不可能有丝绸之路的开辟，也就不会有汉朝同西域或欧洲的文化交流。"),
]


def main():
    for d in DATA:
        p = {
            "paper_id": d["pid"], "year": d["year"], "month": d["month"], "set": d["set"],
            "title": d["title"], "kind": "writing_translation",
            "has_audio": False,
            "shared_with": d["shared_with"], "shared_note": d["shared_note"],
            "listening": {"has_audio": False, "audio": "", "questions": []},
            "reading": None,
            "translation": {"source_zh": d["zh"]},
            "writing": {"prompt": d["prompt"], "opening_sentence": d["opening"],
                        "min_words": 150, "max_words": 200},
            "keys": {},
        }
        fp = os.path.join(PAPERS, d["pid"] + ".json")
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, indent=1)
        print("wrote", fp)


if __name__ == "__main__":
    main()
