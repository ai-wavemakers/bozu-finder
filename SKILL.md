# Creator Finder — 通用博主发现器

帮用户在任何内容平台，找到任何城市/地区、任何领域、指定粉丝量级的博主/ influencers。

**核心理念**: Claude 本身就是执行引擎。本 Skill 不预设平台/城市/领域，而是提供一套通用方法论，Claude 根据用户每次不同的需求，用 WebSearch、WebFetch、Bash/Python、LLM推理 组合执行。

---

## 触发条件

用户说类似话时自动激活：
- "帮我找 XX平台 在 XX城市 的 XX领域 博主"
- "有没有 base XX城市 的 XX平台 博主推荐"
- "XX平台 上做 XX内容 的 XX人 有哪些"
- 任何 `平台` + `城市/地区` + `领域/话题` 的组合

---

## 通用五步法

### Step 1 — 解析需求

从用户输入中提取：
- **平台**: 任何平台名称 (Twitter/X, 小红书, TikTok, YouTube, B站, 抖音, Instagram, LinkedIn, Twitch, Discord...)
- **城市/地区**: 中文名+英文名+别称 (如"杭州"→ Hangzhou, 西湖, 余杭, 阿里, 浙大...)
- **领域/话题**: 中文+英文+同义词 (如"AI"→ artificial intelligence, 大模型, LLM, machine learning, deep learning...)
- **粉丝阈值**: 未说明则默认 10000
- **其他约束**: 语言、内容类型等

### Step 2 — 元搜索 (关键步骤)

用 **WebSearch** 大规模平行搜索已有推荐列表：

```
搜索策略 (多语言、多角度)：
1. "[平台] [城市] [领域] 博主推荐"
2. "[平台] [领域] influencers [城市英文] list"
3. "值得关注的 [平台] [领域] 博主 2024 2025"
4. "GitHub awesome [平台] list [领域]"
5. "[领域] [平台] 博主 合集 推荐关注"
6. "site:github.com [platform] awesome list"
```

同时搜索可能包含博主列表的平台：
- GitHub awesome-xxx 系列
- 知乎专栏推荐文
- 个人博客整理
- 即刻/V2EX/Reddit 讨论帖

**并行执行**: 用多个 WebSearch 同时搜，提高效率和覆盖面。

### Step 3 — 数据获取

根据平台的数据可获取性，自动选择策略：

**分类决策树：**

```
平台数据能直接拿到吗？
├── 是 (SSR页面/公开API)
│   ├── HTML中有结构化数据？ → 爬HTML + 正则提取 + 批量并发
│   ├── 有公开API？          → 调API + 批量查询
│   └── 有RSS/替代前端？     → 用Nitter/Invidious等替代源
│
├── 有第三方数据平台可用？    → 推荐具体工具 + 同时WebSearch已有列表
│   (千瓜/飞瓜/蝉妈妈/HypeAuditor/SocialBlade等)
│
└── 完全封闭？              → 全靠WebSearch已有推荐列表 + 人工线索
```

**Twitter/X 示例** (SSR平台代表):
```
1. 从GitHub列表提取用户名
2. 并发抓取 x.com/{handle} 页面
3. 从HTML的JS router state提取: followers, location, description, name
4. Python并发: ThreadPoolExecutor 10线程, ~5个/秒
```

**YouTube 示例** (公开API平台代表):
```
1. YouTube Data API v3 search→channels
2. 免费额度: 10000 units/day
3. 可获取: subscriberCount, country, description
```

**小红书 示例** (第三方工具平台代表):
```
1. WebSearch: "小红书 [城市] [领域] 博主推荐"
2. 推荐: 千瓜数据 / 新红数据 (可精确筛选城市+领域)
3. 补充: 小红书网页版搜索→用户tab→手动收集
```

**通用抓取脚本**: 仓库中的 `creator_finder.py` 提供Twitter SSR抓取能力，并可作为其他SSR类型平台的模板。

### Step 4 — LLM智能筛选

这是核心差异化步骤。因为**绝大多数博主不在主页写城市**，需要LLM从间接线索推断：

**城市推断线索体系：**
| 线索类型 | 示例 |
|---------|------|
| 公司名 | "阿里/支付宝/蚂蚁" → 杭州 / "腾讯" → 深圳 / "字节" → 北京 |
| 大学名 | "浙大/ZJU" → 杭州 / "清华/北大" → 北京 / "复旦/交大" → 上海 |
| 地名/地标 | "西湖/西溪/滨江" → 杭州 / "浦东/陆家嘴" → 上海 |
| 方言/习惯用语 | 特定地区的表达方式 |
| 其他平台IP属地 | 小红书/B站/抖音显示IP属地 |
| 公司注册地 | 天眼查/企查查可查创始人公司所在地 |

**领域匹配:** 从 bio + 昵称 + 推文内容中匹配行业关键词。

**分級输出：**
- ✅ **确认**: bio的location字段直接标明了目标城市
- ⚠️ **高概率**: location没写但间接线索强烈（如"前阿里P9，杭州创业"）
- 🔍 **待验证**: 有微弱线索需人工点进主页确认

### Step 5 — 输出报告

生成结构化报告，包含：
```
📊 总计: N 个 | ✅确认: M 个 | ⚠️高概率: K 个 | 🔍待验证: J 个

#1 @handle | 昵称
    👥 粉丝数 | 📍 位置 | 🏷️ 领域
    📝 bio简介
    🔗 主页链接
    🏷️ 置信度 + 推断依据
```

保存为JSON文件，方便后续使用。

---

## 使用示例

用户说一句，Claude 自动按五步法执行：

| 用户输入 | Claude行为 |
|---------|-----------|
| "帮我找杭州的AI Twitter博主" | 解析→WebSearch已有列表→抓取GitHub列表→批量爬SSR→LLM筛选杭州+AI→输出 |
| "小红书上海美妆博主有哪些" | 解析→WebSearch推荐贴→推荐千瓜数据→网页版搜索→输出 |
| "YouTube上base日本的华人美食频道" | 解析→WebSearch→YouTube API搜索→LLM筛选日本+华人→输出 |
| "硅谷科技TikTok博主推荐" | 解析→WebSearch→推荐analytics工具→搜索已有列表→输出 |
| "B站深圳数码UP主" | 解析→WebSearch→B站搜索API→火烧云数据→LLM筛选→输出 |

---

## 关键原则

1. **不预设平台** — 用户说什么平台就用什么平台的方法
2. **不预设城市** — 根据每次需求动态展开城市关键词
3. **Claude是引擎** — WebSearch搜列表 + WebFetch读内容 + Bash跑脚本 + LLM做筛选
4. **优先已有列表** — 别人整理过的比自己从零爬快10倍
5. **诚实标注置信度** — 不确定的就是不确定，不要假装知道
6. **城市是难点** — 多数博主不写城市，必须靠LLM推断，分级输出
7. **保存数据** — 所有结果存JSON，方便用户后续使用
