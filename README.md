# Creator Finder 🔍

> 通用跨平台博主发现器 — 一句话帮你在任何平台找到任何城市的任何领域博主

## 这是什么

一个**平台无关、Agent 无关**的博主发现工具。不管你是：
- 🧑‍💻 直接命令行用（`python3 creator_finder.py`）
- 🤖 搭配 AI Agent 用（Claude Code / Codex / Cursor / Copilot / 任意 Agent）
- 👀 手动跟着方法论做

都行。核心是一个 Python CLI + 一套通用方法论。

## 快速开始

```bash
git clone https://github.com/ai-wavemakers/creator-finder.git
cd creator-finder
pip install requests  # 唯一依赖

# 直接搜
python3 creator_finder.py twitter --handles-file users.txt --city 杭州 --topic AI

# 生成搜索建议
python3 creator_finder.py search-suggest --platform 小红书 --city 上海 --topic 美妆
```

## 工作原理

5 步通用方法论，适配任何平台：

```
① 解析需求 → ② 搜索引擎找已有列表 → ③ 数据批量抓取
→ ④ 智能筛选(城市推断+领域匹配) → ⑤ 分级报告 ✅⚠️🔍
```

## 为什么需要这个

找博主最痛的点：**大部分人不在主页写城市**。

Creator Finder 用一套间接推断逻辑解决这个问题——从公司名（"阿里"→杭州）、大学（"浙大"→杭州）、地名（"陆家嘴"→上海）等线索推断博主所在地，并给每个结果标注置信度。

## 示例

| 输入 | 输出 |
|------|------|
| "帮我找杭州的 AI Twitter 博主" | 13个杭州AI博主(9确认+2高概率+2待验证) |
| "小红书上海美妆博主" | 搜索建议 + 推荐千瓜/新红数据平台 |
| "YouTube 日本华人美食频道" | 搜索建议 + YouTube API 查询模板 |

## 适用场景

- 🤝 找博主做品牌推广
- 📊 竞品调研/市场分析
- 📚 搭建个人高质量信息流
- 🌍 出海市场 influencer 调研

## 许可证

MIT
