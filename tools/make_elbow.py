import os, math
BASE = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# 注意：正常出图走 flowchart_tool.py + 外部 JSON，下面这段 routes 根本不读。
# 只有单独运行本脚本时才用；届时可改下面数据，样式逻辑一律不动。
# 下面的 routes 是神艺示例数据，不是固定绑定，换卡组全部替换即可。
# 每条路线：(标题, 副标题, 输出名, 角标说明, steps)
# steps 每一步：(步号, [卡号...], 动作, 说明)
# 卡号现查 ygomd.com/cards/{卡号}；卡图由工具自动下载，手动跑本脚本需先备好。
# ============================================================
routes = [
    (
        '无垢者起手 · 适配你的构筑',
        '终场＝迪亚克特罗斯＋学姐＋珐艺美忒＋小夜骑士＋神艺魔陷',
        'flowchart',
        '红P=涅尔绯多　白P=朱诺璐多　绿P=宙格黎多　猫头鹰=神艺之狱神兽',
        [
            (1,  ['97556336','43871165'], '通招·特招', '通招无垢者，特招绿P'),
            (2,  ['22125101'], '连接召唤', '无垢者+绿P = 轨迹魔术师'),
            (3,  ['25661743','10266279'], '检索', '轨迹检索门与白P'),
            (4,  ['25661743','17473466','70488851'], '堆墓·检索', '门堆红P，检索混绝狱神'),
            (5,  ['10266279','70488851','43871165'], '灵摆召唤', '摆白P+混绝，特招绿P'),
            (6,  ['10266279'], '除外检索', '白P除外，检索并丢弃费用卡'),
            (7,  ['25661743'], '回收', '白P破坏门，门回手'),
            (8,  ['70488851','17473466'], '自炸苏生', '混绝自炸，特招红P'),
            (9,  ['25661743'], '检索', '混绝检索门'),
            (10, ['17473466','25661743','74631897'], '变身', '红P+门 = 未竟神艺(学姐)'),
            (11, ['23829452','44654994'], '检索·盖放', '红P检索猫头鹰，学姐盖夺还'),
            (12, ['97556336'], '苏生', '无垢者墓地效果复活'),
            (13, ['23829452','97556336','27184601'], '连接召唤', '猫头鹰+无垢者 = 迪亚克特罗斯'),
            (14, ['74733322'], '检索', '猫头鹰检索神艺学都'),
            (15, ['74733322'], '放置', '发动神艺学都'),
            (16, ['60946049'], '检索', '学都丢门，检索格拉弗雷鸦'),
            (17, ['60946049','74011784'], '特招·盖放', '格拉弗雷鸦特招，盖改变'),
            (18, ['23599634'], '检索', '改变检索觉醒'),
            (19, ['97434754'], '检索', '学都丢觉醒，检索璃天乐'),
            (20, ['97434754','23599634'], '特招·回收', '璃天乐特招，回收觉醒'),
            (21, ['97434754','43871165','29301450'], '连接召唤', '璃天乐+绿P = S:P小夜骑士(除外1张)'),
            (22, ['34541940'], '检索', '学都丢觉醒，检索珐艺美忒'),
            (23, ['34541940'], '特招', '珐艺美忒特招并检索'),
        ],
    ),
    (
        '混绝狱神起手 · 适配你的构筑',
        '终场＝迪亚克特罗斯＋学姐＋珐艺美忒＋小夜骑士＋神艺魔陷',
        'flowchart_mix',
        '红P=涅尔绯多　白P=朱诺璐多　绿P=宙格黎多　猫头鹰=神艺之狱神兽',
        [
            (1,  ['70488851','25661743'], '自炸·检索', '混绝自炸，检索绝解狱神门'),
            (2,  ['25661743','17473466','97556336'], '堆墓·检索', '门堆红P，检索无垢者'),
            (3,  ['97556336','17473466'], '通招·特招', '通招无垢者，特招红P'),
            (4,  ['17473466','74631897'], '变身', '红P+费用卡 = 未竟神艺(学姐)'),
            (5,  ['23829452','74733322'], '检索', '红P检索猫头鹰，学姐检索学都'),
            (6,  ['23829452','97556336','27184601'], '连接召唤', '猫头鹰+无垢者 = 迪亚克特罗斯'),
            (7,  ['23599634'], '检索', '猫头鹰检索觉醒'),
            (8,  ['74733322','60946049'], '检索·特招', '学都丢觉醒，检索并特招格拉弗雷鸦'),
            (9,  ['74011784','97434754'], '盖放·检索', '格拉弗雷鸦盖改变，检索璃天乐'),
            (10, ['97434754','74011784'], '特招·回收', '璃天乐特招，回收改变'),
            (11, ['97434754','60946049','29301450'], '连接召唤', '璃天乐+格拉弗雷鸦 = S:P小夜骑士'),
            (12, ['34541940'], '检索·特招', '学都丢改变，检索并特招珐艺美忒'),
        ],
    ),
]

# ============================ 以下样式逻辑不要改 ============================
CARD_W, CARD_H = 104, 152
GAP = 5
MAX_CARDS = 3
CARD_ROW_GAP = 6
GAP_X = 58
GAP_Y = 66
MARGIN_X, MARGIN_Y = 40, 138
LABEL_H = 38
W = 1880

def group_of(imgs):
    per = min(len(imgs), MAX_CARDS)
    nrows = math.ceil(len(imgs) / MAX_CARDS)
    return per * CARD_W + (per - 1) * GAP, nrows * CARD_H + (nrows - 1) * CARD_ROW_GAP

def render(title, subtitle, outbase, badge, steps):
    laid, y, idx, row = [], MARGIN_Y, 0, 0
    while idx < len(steps):
        row_items, total_w = [], 0
        while idx < len(steps):
            gw, gh = group_of(steps[idx][1])
            add = gw + (GAP_X if row_items else 0)
            if total_w + add > W - 2 * MARGIN_X and row_items:
                break
            row_items.append((idx, gw, gh))
            total_w += add
            idx += 1
        row_h = max(gh for _, _, gh in row_items)
        if row % 2 == 0:
            x = MARGIN_X
            for si, gw, gh in row_items:
                laid.append((si, x, y, gw, gh, row))
                x += gw + GAP_X
        else:
            x = W - MARGIN_X
            for si, gw, gh in row_items:
                x -= gw
                laid.append((si, x, y, gw, gh, row))
                x -= GAP_X
        y += row_h + LABEL_H + GAP_Y
        row += 1
    H = y + 20

    laid.sort()
    pos = {si: (x, y, gw, gh, r) for si, x, y, gw, gh, r in laid}
    parts, arrows = [], []
    for si, x, cy, gw, gh, r in laid:
        num, imgs, action, desc = steps[si]
        imgs_html = ''.join(
            f'<img class="card" style="left:{x+cc*(CARD_W+GAP):.1f}px;top:{cy+rr*(CARD_H+CARD_ROW_GAP):.1f}px" src="cardimgs/{cid}.webp">'
            for j, cid in enumerate(imgs)
            for rr, cc in [divmod(j, MAX_CARDS)]
        )
        label_y = cy + gh + 3
        # 靠右步骤的标签若会超出画布右缘，整块左移，避免文字被裁
        def tw(s, fs):
            return sum(fs if ord(c) > 127 else fs * 0.55 for c in s)
        need = max(tw(action, 16), tw(desc, 13))
        num_x, text_x = x, x + 42
        if text_x + need > W - 12:
            num_x -= text_x + need - (W - 12)
            text_x = num_x + 42
        parts.append(f'''
    {imgs_html}
    <div class="num" style="left:{num_x:.1f}px;top:{label_y:.1f}px">{num}</div>
    <div class="action" style="left:{text_x:.1f}px;top:{label_y+1:.1f}px">{action}</div>
    <div class="desc" style="left:{text_x:.1f}px;top:{label_y+22:.1f}px">{desc}</div>''')

    # 直角折线箭头：所有转折都是 90 度，没有任何斜线段
    for si in range(len(steps) - 1):
        x1, y1, gw1, gh1, r1 = pos[si]
        x2, y2, gw2, gh2, r2 = pos[si + 1]
        if r1 == r2:
            if r1 % 2 == 0:
                ax, ay = x1 + gw1 + 6, y1 + gh1 / 2
                bx, by = x2 - 8, y2 + gh2 / 2
            else:
                ax, ay = x1 - 6, y1 + gh1 / 2
                bx, by = x2 + gw2 + 8, y2 + gh2 / 2
            if abs(ay - by) > 1:              # 高度不同也走折线，杜绝斜线
                mx = (ax + bx) / 2
                d = f'M {ax:.1f} {ay:.1f} L {mx:.1f} {ay:.1f} L {mx:.1f} {by:.1f} L {bx:.1f} {by:.1f}'
            else:
                d = f'M {ax:.1f} {ay:.1f} L {bx:.1f} {by:.1f}'
        else:
            # 换行：底部中心 → 竖直下 → 水平折 → 竖直下到下一行顶部中心
            sx, sy = x1 + gw1 / 2, y1 + gh1 + LABEL_H + 2
            ex, ey = x2 + gw2 / 2, y2 - 8
            my = (sy + ey) / 2
            d = f'M {sx:.1f} {sy:.1f} L {sx:.1f} {my:.1f} L {ex:.1f} {my:.1f} L {ex:.1f} {ey:.1f}'
        arrows.append(f'<path d="{d}" class="arr"/>')

    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
body{{margin:0;background:#eef4fb;color:#1c2b3a;font-family:"Microsoft YaHei","PingFang SC",sans-serif}}
.wrap{{position:relative;width:{W}px;height:{H}px;background:radial-gradient(circle at 30% 8%,#f7fbff,#dce9f8);overflow:hidden}}
h1{{position:absolute;left:40px;top:24px;font-size:30px;font-weight:500;margin:0;color:#17365d}}
.sub{{position:absolute;left:40px;top:64px;font-size:16px;color:#53708f}}
.badge{{position:absolute;right:40px;top:30px;padding:6px 12px;border:1px solid #99b4d0;border-radius:7px;background:#fff;font-size:13px;color:#31527a}}
.card{{position:absolute;width:{CARD_W}px;height:{CARD_H}px;border-radius:5px;border:1px solid #6f8aa6;background:#fff}}
.num{{position:absolute;width:34px;height:34px;border-radius:50%;border:2px solid #1f5fa8;background:#fff;color:#1f5fa8;font-size:17px;font-weight:600;text-align:center;line-height:32px}}
.action{{position:absolute;font-size:16px;font-weight:700;color:#111;white-space:nowrap}}
.desc{{position:absolute;font-size:13px;color:#37474f;white-space:nowrap}}
.arr{{fill:none;stroke:#1e88e5;stroke-width:3;stroke-linejoin:round;stroke-linecap:round;marker-end:url(#ah)}}
svg{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;pointer-events:none}}
</style></head><body><div class="wrap">
<h1>展开流程 · {title}</h1>
<div class="sub">Master Duel 大师规则 · {len(steps)} 步 · {subtitle}</div>
<div class="badge">{badge}</div>
<svg viewBox="0 0 {W} {H}"><defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1L8 5L1 9Z" fill="#1e88e5"/></marker></defs>{''.join(arrows)}</svg>
{''.join(parts)}
</div></body></html>'''
    hp = os.path.join(BASE, f'{outbase}.html')
    open(hp, 'w', encoding='utf-8').write(html)
    print(hp, W, H, 'rows', row)
    return hp, H

if __name__ == '__main__':
    for title, subtitle, outbase, badge, steps in routes:
        render(title, subtitle, outbase, badge, steps)
