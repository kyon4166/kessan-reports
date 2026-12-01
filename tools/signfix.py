#!/usr/bin/env python3
"""決算短信HTMLの符号表記を統一する。
ルール:
  損失・マイナスの絶対額  -> △   (例: 営業損失 △1.58億円)
  対前期比などの増減率/額 -> +/- (例: +5.2% / -14.4%)
  ▲ と ▼ は廃止
"""
import re, sys, os

GAP = r'(?:<[^>]*>|[\s　]|&nbsp;)*'          # 記号と数値の間に挟まりうるもの
NUM = r'[0-9][0-9,]*(?:\.[0-9]+)?'
PCT = r'[%％]'
UNIT = r'(?:億|兆|円|pt|ポイント|百万|千円|株|倍)'

def convert(s):
    n = {}
    def sub(pat, repl, key):
        nonlocal s
        s, k = re.subn(pat, repl, s)
        n[key] = n.get(key, 0) + k

    # 1) ▲/▼/△ + 数値 + %  -> +/- （率は必ず符号表記）
    sub(rf'▲{GAP}({NUM}{GAP}{PCT})', r'+\1', '率: ▲ -> +')
    sub(rf'▼{GAP}({NUM}{GAP}{PCT})', r'-\1', '率: ▼ -> -')
    sub(rf'△{GAP}({NUM}{GAP}{PCT})', r'-\1', '率: △ -> -')

    # 2) ▲/▼ + 数値 + 単位 -> ▲は+、▼は△（マイナスの額は△で統一）
    sub(rf'▲{GAP}({NUM}{GAP}{UNIT})', r'+\1', '額: ▲ -> +')
    sub(rf'▼{GAP}({NUM}{GAP}{UNIT})', r'△\1', '額: ▼ -> △')

    # 3) 数値を伴わない ▲/▼ は削除（直後の空白も1つ畳む）
    sub(r'▲[ 　]?', '', '記号のみ: ▲ 削除')
    sub(r'▼[ 　]?', '', '記号のみ: ▼ 削除')

    # 4) 全角符号を半角に（直後が数字のときのみ。－=減算演算子は対象外）
    sub(r'＋(?=[0-9])', '+', '全角: ＋ -> +')
    sub(r'−(?=[0-9])', '-', '全角: − -> -')

    return s, n

def main():
    dst = sys.argv[1]
    files = sorted(f for f in os.listdir(dst) if f.endswith('.html'))
    total, changed = {}, 0
    for f in files:
        p = os.path.join(dst, f)
        src = open(p, encoding='utf-8').read()
        out, n = convert(src)
        if out != src:
            open(p, 'w', encoding='utf-8').write(out)
            changed += 1
        for k, v in n.items():
            total[k] = total.get(k, 0) + v
    print(f'対象 {len(files)} ファイル / 変更 {changed} ファイル')
    for k in sorted(total):
        if total[k]: print(f'  {k:<22} {total[k]}')
    print(f'  {"合計置換":<22} {sum(total.values())}')

main()
