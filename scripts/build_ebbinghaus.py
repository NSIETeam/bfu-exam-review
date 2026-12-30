#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the offline Ebbinghaus spaced-repetition review suite from verified sources."""
import os, re, json, html as H
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/ebbinghaus/data'
OUT = ROOT / 'ebbinghaus'
OUT.mkdir(exist_ok=True)

def plain(s):
    s = re.sub(r'<[^>]+>', ' ', str(s or ''))
    s = H.unescape(s).replace('*', '')
    return re.sub(r'\s+', ' ', s).strip()

def cards_from_ch(ch, sub):
    out = []
    for c in ch:
        ch_label = ('导论' if c.get('label') == '导论' else (c.get('label') or f'第{c["n"]}章')) + ' · ' + plain(c.get('t',''))
        if c.get('core'):
            out.append({'sub': sub, 'ch': ch_label, 'kind': '章节主线',
                        'q': f'{sub}「{plain(c.get("t",""))}」这一章的主线是什么？',
                        'a': plain(c['core'])})
        for tr in c.get('tricks', []):
            m = plain(tr.get('m',''))
            g = plain(tr.get('g',''))
            lst = [plain(x) for x in tr.get('list', []) if plain(x)]
            note = plain(tr.get('note',''))
            if not (m or lst): continue
            a = '\n'.join('• ' + x for x in lst)
            if note: a += '\n易混点：' + note
            out.append({'sub': sub, 'ch': ch_label, 'kind': '口诀速记',
                        'q': f'口诀「{m}」对应什么考点？' + (f'（{g}）' if g else ''),
                        'a': a})
    return out

QUICK_MAP = {'概率论.html':'概率论', '数据结构.html':'数据结构', '计组.html':'计算机组成原理', '数电.html':'数字电子技术'}

def cards_from_quick():
    out = []
    for fn, sub in QUICK_MAP.items():
        s = (DATA / 'quick' / fn).read_text(encoding='utf-8')
        cur_h2 = ''
        for block in re.findall(r'<h2[^>]*>.*?</h2>|(?:<table[\s\S]*?</table>)|(?:<ul[\s\S]*?</ul>)|(?:<ol[\s\S]*?</ol>)|(?:<pre[\s\S]*?</pre>)', s):
            if block.startswith('<h2'):
                cur_h2 = plain(block[4:-5])
                continue
            if block.startswith('<table'):
                rows = re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', block)
                hdr = [plain(x) for x in re.findall(r'<t[hd][^>]*>([\s\S]*?)</t[hd]>', rows[0])] if rows else []
                for r in rows[1:]:
                    cells = [plain(x) for x in re.findall(r'<t[hd][^>]*>([\s\S]*?)</t[hd]>', r)]
                    if len(cells) < 2 or not cells[0]: continue
                    key = cells[0]
                    rest = cells[1:]
                    if hdr and len(hdr) == len(cells) and len(rest) >= 2:
                        a = '\n'.join(f'{hdr[i]}：{rest[i-1]}' for i in range(1, len(cells)) if rest[i-1])
                    else:
                        a = '；'.join(x for x in rest if x)
                    if not a: continue
                    q = f'{cur_h2 or "速记表"}：{key} 的要点是什么？'
                    out.append({'sub': sub, 'ch': cur_h2 or '快速复习', 'kind': '公式速记', 'q': q, 'a': a})
            elif block.startswith(('<ul','<ol')):
                for li in re.findall(r'<li[^>]*>([\s\S]*?)</li>', block):
                    t = plain(li)
                    if len(t) < 12: continue
                    # 拆成「概念：解释」式问答
                    m = re.match(r'^(.{2,28}?)[：:]\s*(.{8,})$', t)
                    if m:
                        q = f'{cur_h2 or "考前速记"}：{m.group(1)}是什么？'
                        a = m.group(2)
                    else:
                        q = f'{cur_h2 or "考前速记"}：请复述「{t[:24]}」相关要点'
                        a = t
                    out.append({'sub': sub, 'ch': cur_h2 or '快速复习', 'kind': '必背要点', 'q': q, 'a': a})
    return out

def cards_from_bank():
    bank = json.loads((ROOT / 'src/stem-quiz/data/bank.json').read_text(encoding='utf-8'))
    out = []
    for q in bank:
        if q['type'] == 'single':
            ans = q['o'][q['a']]
            a = f'正确答案：{ans}'
            if q.get('e'): a += '\n解析：' + q['e']
        elif q['type'] == 'tf':
            a = '正确（√）' if q['a'] == 0 else '错误（×）'
            if q.get('e'): a += '\n解析：' + q['e']
        elif q['type'] == 'fill':
            a = q['a']
        else:
            continue
        if len(q['q']) > 220 or len(a) > 420: continue
        out.append({'sub': q['sub'], 'ch': q['topic'], 'kind': '真题记忆',
                    'q': q['q'], 'a': a,
                    'src': f'模拟卷{q["paper"]} · 第{q["n"]}题'})
    return out

def main():
    cards = []
    cards += cards_from_ch(json.loads((DATA/'xi_ch.json').read_text(encoding='utf-8')), '习概')
    cards += cards_from_ch(json.loads((DATA/'mao_ch.json').read_text(encoding='utf-8')), '毛概')
    cards += cards_from_quick()
    cards += cards_from_bank()
    for i, c in enumerate(cards, 1):
        c['id'] = 'C%04d' % i
    (OUT / 'data').mkdir(exist_ok=True)
    (OUT / 'data/cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print('cards:', len(cards))
    print(Counter(c['sub'] for c in cards))
    print(Counter(c['kind'] for c in cards))
    for c in cards[:3] + cards[160:163]:
        print('  sample:', c['sub'], c['kind'], c['q'][:80], '=>', c['a'][:100].replace('\n',' / '))

if __name__ == '__main__':
    main()
