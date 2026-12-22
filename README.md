# 卡组展开流程图工具（大师决斗）

把卡组展开步骤做成一张流程图：**真实卡图 + 编号圆圈 + 蓝色直角折线箭头**，输出 PNG 和可编辑 HTML。

工具与卡组无关，代码里没有任何卡名。换卡组只需写一份 JSON 数据源，代码一行不用改。

## 目录结构

```
card-combo-flowchart/
├── README.md          本文件
├── SOP.md             完整操作手册（先读它）
└── tools/
    ├── flowchart_tool.py   一键出图工具
    ├── make_elbow.py       渲染模块（被工具调用，须与工具同目录）
    └── png_crop.py         构筑截图切图放大（按自己构筑定制时用）
```

## 环境要求

- Python 3
- **Edge 浏览器**（工具会自动找安装路径；若未装在默认位置需改 `flowchart_tool.py` 顶部的 `EDGE` 路径）
- `curl`（下载卡图用）
- 联网（卡图从 `ygomd.com` 抓取）

## 快速开始

1. 写数据源 `deck.json`（UTF-8），格式见下方或 `SOP.md` 第三节。
2. 出图：

```bash
cd tools
python flowchart_tool.py ../deck.json
```

工具会自动：下载缺失卡图 → 生成 HTML → 用 Edge 截图 PNG。卡图缓存在 `tools/cardimgs/`，已有则跳过。

## JSON 格式

```json
{
  "title": "卡组名",
  "routes": [
    {
      "title": "起手名",
      "subtitle": "终场说明",
      "outbase": "flowchart",
      "badge": "本卡组的简称对照",
      "steps": [
        [1, ["卡号1", "卡号2"], "动作", "这一步的说明"]
      ]
    }
  ]
}
```

- `steps` 每项 = `[步号, [卡号...], 动作, 说明]`
- 卡号现查 `ygomd.com/cards/{卡号}`，卡图由工具自动下载
- 一条路线生成一对 `{outbase}.png` / `{outbase}.html`；多路线在 `routes` 里加多项

## 两种模式

- **A. 复刻现成展开**：给一个现成 combo，照原样做，**不需要核对卡池**。
- **B. 按自己构筑定制**：需要先用 `png_crop.py` 识别构筑，逐卡核对卡池再定路线。

详细流程、样式约定、历史踩坑见 [SOP.md](SOP.md)。

## 说明

- 卡图、JSON 数据、生成的 PNG/HTML 都不入库（见 `.gitignore`），由工具按卡号现下现生成。
- `make_elbow.py` 顶部内嵌的 `routes` 是示例数据，走工具时**不读它**，只有单独运行该脚本才用。
- （把工具和手册以及展开流程发给ai让他自己干就行，本工具为ai制作）
