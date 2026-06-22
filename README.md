# Creator Finder 🔍

> 通用跨平台博主发现器 — 一句话帮你在任何平台找到任何城市的任何领域博主

## 这是什么

Creator Finder 是一个 **Claude Code Skill**。你只需要说一句话：

- *"帮我找杭州的 AI Twitter 博主"*
- *"小红书上海美妆博主有哪些"*
- *"YouTube 上 base 日本的华人美食频道"*
- *"硅谷科技 TikTok 博主推荐"*

Claude 会自动执行一套 **5 步通用方法论**：解析需求 → 元搜索已有列表 → 获取数据 → LLM 智能筛选 → 输出分级报告。

**不预设平台、不预设城市、不预设领域。** 每次需求不同，Claude 自动适配。

## 快速开始

### 安装

```bash
# 1. 克隆仓库
git clone https://github.com/YOUR_USERNAME/creator-finder.git

# 2. 复制 Skill 到 Claude Code 配置目录
mkdir -p ~/.claude/skills/creator-finder
cp SKILL.md ~/.claude/skills/creator-finder/
cp creator_finder.py ~/.claude/skills/creator-finder/
```

### 使用

安装后，直接在 Claude Code 对话中说：

```
帮我找杭州的 AI Twitter 博主，粉丝 1 万以上
```

Claude 会自动识别并执行完整流程。

### 命令行工具

`creator_finder.py` 也可以独立使用：

```bash
# 从用户名列表批量抓取 Twitter 资料
python3 creator_finder.py twitter --handles-file users.txt --city 杭州 --topic AI

# 从 GitHub README 提取用户名
python3 creator_finder.py extract --url https://github.com/xxx/awesome-list/README.md

# 生成 WebSearch 搜索建议
python3 creator_finder.py search-suggest --platform 小红书 --city 上海 --topic 美妆
```

## 工作原理

### 🔄 通用五步法

```
用户输入: "XX平台 XX城市 XX领域"
     │
     ▼
┌──────────────────────────────────────────┐
│ Step 1: 解析需求                          │
│ 提取平台/城市(中英文+别称)/领域(同义词)/粉丝阈值  │
├──────────────────────────────────────────┤
│ Step 2: 元搜索                            │
│ WebSearch 并行搜索 GitHub/知乎/博客/即刻    │
│ 已有的推荐列表和 curated lists             │
├──────────────────────────────────────────┤
│ Step 3: 数据获取                          │
│ 根据平台类型自动选择：                      │
│ • SSR页面 → HTML抓取 + 批量并发             │
│ • 公开API → 调API批量查询                  │
│ • 第三方平台 → 推荐工具 + WebSearch补充      │
│ • 完全封闭 → 全靠已有列表                   │
├──────────────────────────────────────────┤
│ Step 4: LLM 智能筛选                      │
│ 从bio/公司/大学/地名/方言等间接线索推断城市    │
│ 匹配领域关键词 → 计算综合得分                │
│ 分级: ✅确认 / ⚠️高概率 / 🔍待验证           │
├──────────────────────────────────────────┤
│ Step 5: 输出报告                          │
│ 格式化终端报告 + JSON数据文件               │
└──────────────────────────────────────────┘
```

### 🏷️ 城市推断线索

大多数博主不在主页写城市。Creator Finder 用 LLM 从以下线索推断：

| 线索类型 | 示例 |
|---------|------|
| 公司名 | "阿里/支付宝" → 杭州，"腾讯" → 深圳 |
| 大学名 | "浙大/ZJU" → 杭州，"复旦" → 上海 |
| 地名 | "西湖/滨江" → 杭州，"陆家嘴" → 上海 |
| 其他平台IP属地 | B站/小红书/抖音显示IP属地 |
| 公司注册地 | 天眼查/企查查查创始人所在城市 |

### 📊 输出示例

```
╔══════════════════════════════════════════════════════════════╗
║  Twitter/X · 杭州 · AI 博主清单                                ║
╚══════════════════════════════════════════════════════════════╝
📊 总计: 13 | ✅确认: 9 | ⚠️高概率: 2 | 🔍待验证: 2

── ✅ 确认在杭州的博主 (9 个) ──

  #1 @Barret_China
      👥 81,972 | 📍 Hangzhou
      📝 AI Engineer | Cloud Native | 小胡子哥，一个有趣的灵魂

  #2 @CarsonYangk8s
      👥 29,247 | 📍 Hangzhou
      📝 Sealos 开发者布道师，专注于 AI 与云原生技术研究
...
```

## 适用场景

| 场景 | 示例 |
|------|------|
| 🤝 商务合作 | 找特定城市的博主做品牌推广 |
| 📊 竞品调研 | 分析某个领域在某个地区的博主生态 |
| 🧑‍💻 招聘找人 | 通过博主找某个城市的技术人才 |
| 🌍 出海调研 | 了解海外某地区某领域的 influencer |
| 📚 信息源搭建 | 构建某个城市+领域的优质信息流 |

## 支持平台

不预设平台。你提到什么平台，就适配什么平台。常见的有：

Twitter/X · 小红书 · TikTok · YouTube · B站 · 抖音 · Instagram · LinkedIn · Twitch · GitHub · 即刻 · 知乎 · Discord · Spotify · Substack ...

## 限制与说明

1. **城市标识是最大难点** — 多数博主bio不写城市，需LLM推断，结果分置信度
2. **平台数据可获取性差异大** — Twitter较开放，小红书/抖音等封闭平台依赖第三方工具
3. **粉丝数动态变化** — 数据有时效性，建议标注抓取日期
4. **遵守平台ToS** — 只抓取公开数据，控制请求频率
5. **Claude Code 依赖** — 本 Skill 设计为 Claude Code 对话中使用，核心能力来自 LLM

## 许可证

MIT License — 随意使用、修改、分发。

## 作者

Created with Claude Code. 欢迎贡献和改进。
