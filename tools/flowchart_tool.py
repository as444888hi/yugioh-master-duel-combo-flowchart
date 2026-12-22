#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
流程图自动化工具 —— 配合《卡组展开流程图制作SOP》使用。

一条命令完成：读步骤数据 → 自动下载缺失卡图 → 生成 HTML → Edge 截图 PNG。

用法：
    python flowchart_tool.py deck.json

本工具与卡组无关：代码里没有任何卡名，只做布局/折线/下载卡图/截图。
换卡组只需写一份新的 deck.json，代码一行不用改。

deck.json 格式（UTF-8，卡名/卡号均为占位示意，实际按新卡组填写）：
{
  "title": "卡组名",
  "routes": [
    {
      "title": "起手名",
      "subtitle": "终场说明",
      "outbase": "flowchart",
      "badge": "本卡组的简称对照",
      "steps": [
        [1, ["卡号1", "卡号2"], "动作", "这一步的说明"],
        ...
      ]
    }
  ]
}

说明：
  - steps 每项 = [步号, [卡号...], 动作, 说明]
  - 卡号现查 ygomd.com/cards/{卡号}，卡图自动下载到 cardimgs/{卡号}.webp
  - 已存在的卡图不会重复下载
  - 截图路径中的空格自动编码为 %20，高度自动按 HTML 实际高度取值
"""
import os, sys, json, re, subprocess, time

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, 'cardimgs')
EDGE = None
for p in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
          r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'):
    if os.path.exists(p):
        EDGE = p
        break

def ensure_cardimg(cid):
    """确保 cardimgs/{cid}.webp 存在，缺则从 ygomd 下载。返回是否新下载。"""
    os.makedirs(IMG_DIR, exist_ok=True)
    out = os.path.join(IMG_DIR, f'{cid}.webp')
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return False
    try:
        # 抓卡页拿 og:image
        page = subprocess.run(
            ['curl', '-L', '--ssl-no-revoke', '--max-time', '25', '-s',
             f'https://ygomd.com/cards/{cid}'],
            capture_output=True, timeout=40,
        ).stdout.decode('utf-8', 'ignore')
        m = re.search(r'<meta property="og:image" content="([^"]+)"', page)
        if not m:
            print(f'  [警告] 卡号 {cid} 未找到卡图地址，跳过')
            return False
        # 带防盗链参数下载
        subprocess.run(
            ['curl', '-L', '--ssl-no-revoke', '--max-time', '25', '-s',
             '-A', 'Mozilla/5.0', '-e', 'https://ygomd.com/', m.group(1), '-o', out],
            timeout=40, check=True,
        )
        ok = os.path.exists(out) and os.path.getsize(out) > 0
        print(f'  [下载] {cid}.webp {"OK" if ok else "失败"}')
        return ok
    except Exception as e:
        print(f'  [警告] 卡号 {cid} 下载出错: {e}')
        return False

def collect_cardids(routes):
    ids = []
    for r in routes:
        for s in r['steps']:
            for cid in s[1]:
                if cid not in ids:
                    ids.append(cid)
    return ids

def screenshot(html_path, outbase, H, width=1880):
    """用 Edge 无头截图，路径空格编码 %20，高度取 H+20。"""
    if not EDGE:
        print('  [错误] 未找到 Edge，跳过截图')
        return None
    png = os.path.join(BASE, f'{outbase}.png')
    file_url = 'file:///' + html_path.replace('\\', '/').replace(' ', '%20')
    H = int(H)
    cmd = [EDGE, '--headless', '--disable-gpu', '--hide-scrollbars',
           '--force-device-scale-factor=1',
           f'--window-size={width},{H + 20}',
           f'--screenshot={png}', file_url]
    subprocess.run(cmd, capture_output=True, timeout=90)
    ok = os.path.exists(png) and os.path.getsize(png) > 0
    print(f'  [截图] {outbase}.png {"OK" if ok else "失败"}  {width}x{H + 20}')
    return png if ok else None

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    data_path = sys.argv[1]
    with open(data_path, encoding='utf-8') as f:
        data = json.load(f)
    routes = data['routes']
    deck = data.get('title', '卡组')

    print(f'=== {deck} · {len(routes)} 条路线 ===')

    # 1) 下载卡图
    ids = collect_cardids(routes)
    print(f'[1/3] 检查卡图 {len(ids)} 张 ...')
    for cid in ids:
        ensure_cardimg(cid)

    # 2) 生成 HTML（复用渲染模块）
    print('[2/3] 生成 HTML ...')
    sys.path.insert(0, BASE)
    from make_elbow import render as render_route
    built = []
    for r in routes:
        hp, H = render_route(r['title'], r['subtitle'], r['outbase'], r['badge'], r['steps'])
        built.append((hp, r['outbase'], H))

    # 3) 截图
    print('[3/3] 截图 PNG ...')
    for hp, outbase, H in built:
        screenshot(hp, outbase, H)

    print('=== 完成 ===')
    for hp, outbase, H in built:
        print(f'  {outbase}.png / .html  (高度 {H})')

if __name__ == '__main__':
    main()
