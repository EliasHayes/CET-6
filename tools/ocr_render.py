# -*- coding: utf-8 -*-
"""对文字层编码损坏的 PDF 用渲染成图的方式重新 OCR。"""
import os
import sys
import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'raw')

SRC = {
    '2020-09-2_ans': r'C:\Users\huang\Desktop\Folder\英语六级\cet6_2020\cet6_2020_09_2_ans.pdf',
    '2020-09-3_paper': r'C:\Users\huang\Desktop\Folder\英语六级\cet6_2020\cet6_2020_09_3.pdf',
    '2020-09-3_ans': r'C:\Users\huang\Desktop\Folder\英语六级\cet6_2020\cet6_2020_09_3_ans.pdf',
}


def main():
    engine = RapidOCR()
    for key, pdf in SRC.items():
        if not os.path.exists(pdf):
            print('skip missing', key)
            continue
        dst = os.path.join(OUT, key + '.txt')
        doc = pymupdf.open(pdf)
        parts = []
        for i, page in enumerate(doc, 1):
            pix = page.get_pixmap(dpi=200)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
            if pix.n == 4:
                img = img[:, :, :3]
            res, _ = engine(img)
            lines = [r[1] for r in res] if res else []
            parts.append('===== PAGE %d =====\n%s\n' % (i, '\n'.join(lines)))
            print('ocr', key, 'page', i, len(lines))
        with open(dst, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(parts))
        print('written', dst, os.path.getsize(dst))


if __name__ == '__main__':
    main()
