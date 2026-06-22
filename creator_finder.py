#!/usr/bin/env python3
"""
Creator Finder — 通用博主发现工具箱
提供跨平台的数据抓取辅助能力。
Claude 作为主引擎调用此脚本完成批量数据获取。
"""

import re
import json
import time
import sys
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from datetime import datetime
from collections import Counter

# ─── HTTP 请求 ──────────────────────────────────────────

import requests as _requests

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

def _session():
    s = _requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s

def fetch(url, timeout=20, retries=3):
    """带重试的 GET 请求"""
    sess = _session()
    for i in range(retries):
        try:
            r = sess.get(url, timeout=timeout)
            if r.status_code == 200:
                return r
            time.sleep(1 + i)
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2)
    return None

# ─── 字符串处理 ─────────────────────────────────────────

def unescape_js(s):
    """反转义 JS 字符串"""
    return s.replace('\\"', '"').replace('\\n', ' ').replace('\\t', ' ').replace('\\\\', '\\')

# ─── Twitter/X 抓取 ─────────────────────────────────────

def twitter_extract(html, handle):
    """从 Twitter SSR 页面提取用户资料"""
    fc = re.findall(r'followers:(\d+)', html)
    if not fc:
        return None
    return {
        "platform": "twitter",
        "handle": handle,
        "name": unescape_js((re.findall(r'name:"((?:[^"\\]|\\.)*)"', html) or [""])[0]),
        "followers": int(fc[0]),
        "following": int((re.findall(r'following:(\d+)', html) or ["0"])[0]),
        "tweets": int((re.findall(r'tweets:(\d+)', html) or ["0"])[0]),
        "location": unescape_js((re.findall(r'location:"((?:[^"\\]|\\.)*)"', html) or [""])[0]),
        "description": unescape_js((re.findall(r'description:"((?:[^"\\]|\\.)*)"', html) or [""])[0]),
        "url": f"https://x.com/{handle}",
        "scraped_at": datetime.now().isoformat(),
    }

def twitter_batch(handles, min_followers=10000, max_workers=10):
    """批量抓取 Twitter 用户资料"""
    results = []
    stats = {"success": 0, "failed": 0, "not_found": 0}
    locks = {k: Lock() for k in stats}

    def _one(h):
        try:
            r = fetch(f"https://x.com/{h}")
            if not r: return _inc("failed")
            if r.status_code == 404: return _inc("not_found")
            d = twitter_extract(r.text, h)
            if d:
                _inc("success")
                return d if d["followers"] >= min_followers else None
            return _inc("failed")
        except Exception:
            return _inc("failed")

    def _inc(k):
        with locks[k]: stats[k] += 1
        return None

    print(f"🔍 抓取 {len(handles)} 个 Twitter 账号 (min {min_followers:,} followers)...")
    t0 = time.time()
    done = 0

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        fut = {ex.submit(_one, h): h for h in handles}
        for f in as_completed(fut):
            done += 1
            if done % 50 == 0:
                e = time.time() - t0
                print(f"  [{done}/{len(handles)}] ✅{stats['success']} "
                      f"❌{stats['failed']} 404:{stats['not_found']} | {done/e:.1f}/s")
            d = f.result()
            if d:
                results.append(d)

    results.sort(key=lambda x: x["followers"], reverse=True)
    elapsed = time.time() - t0
    print(f"✅ 完成: {elapsed:.0f}s | 匹配 {len(results)} 个")
    return results, stats

# ─── GitHub 列表提取 ────────────────────────────────────

def extract_handles_from_markdown(url_or_text, platform="twitter"):
    """从 GitHub README 等 Markdown 提取用户名"""
    if url_or_text.startswith("http"):
        r = fetch(url_or_text)
        text = r.text if r else url_or_text
    else:
        text = url_or_text

    patterns = {
        "twitter": [r'https?://(?:x|twitter)\.com/(\w{1,15})', r'(?:^|\s)@(\w{1,15})'],
        "instagram": [r'https?://(?:www\.)?instagram\.com/(\w{1,30})'],
        "youtube": [r'https?://(?:www\.)?youtube\.com/@(\w{1,30})'],
        "tiktok": [r'https?://(?:www\.)?tiktok\.com/@(\w{1,30})'],
        "bilibili": [r'https?://space\.bilibili\.com/(\d+)'],
    }

    handles = set()
    for pat in patterns.get(platform, patterns["twitter"]):
        handles.update(re.findall(pat, text, re.I))

    # 过滤误匹配
    noise = {"com","https","http","www","twitter","share","intent","search","home",
             "explore","notifications","messages","settings","signup","login","i","hashtag"}
    return sorted(h for h in handles if h.lower() not in noise and len(h) >= 2)

# ─── 关键词展开 ─────────────────────────────────────────

# 城市关键词库（可按需扩展）
CITY_KEYWORDS = {
    "杭州": ["杭州","hangzhou","zhejiang","浙江","良渚","liangzhu","滨江","binjiang",
             "余杭","yuhang","西湖","xihu","阿里","alibaba","支付宝","alipay",
             "网易","netease","浙大","zju","西溪","云栖","钱塘"],
    "上海": ["上海","shanghai","浦东","pudong","陆家嘴","lujiazui","静安","徐汇","杨浦","张江","外滩"],
    "北京": ["北京","beijing","朝阳","海淀","望京","中关村","西二旗","昌平","大兴","清华","北大","五道口"],
    "深圳": ["深圳","shenzhen","南山","福田","宝安","腾讯","tencent","华为","huawei","华强北"],
    "广州": ["广州","guangzhou","天河","越秀","荔湾","海珠","番禺","白云"],
    "硅谷": ["silicon valley","san francisco","sf","palo alto","mountain view",
             "san jose","cupertino","menlo park","bay area","湾区","california","CA"],
    "纽约": ["new york","nyc","ny","manhattan","brooklyn","queens","华尔街","wall street"],
    "伦敦": ["london","uk","england","united kingdom","camden","shoreditch"],
    "东京": ["tokyo","東京","日本","japan","shibuya","shinjuku","港区","千代田"],
    "新加坡": ["singapore","sg","新加坡","marina","orchard"],
    "柏林": ["berlin","germany","deutschland","kreuzberg","mitte"],
}

# 领域关键词库（可按需扩展）
TOPIC_KEYWORDS = {
    "AI": ["ai","artificial intelligence","人工智能","llm","大模型","大语言模型",
           "machine learning","机器学习","deep learning","深度学习","prompt","agent",
           "智能体","gpt","chatgpt","claude","openai","stable diffusion","aigc",
           "generative ai","copilot","transformer","neural network","神经网络"],
    "科技": ["tech","技术","科技","程序员","开发者","engineer","developer",
             "软件","coding","编程","开源","open source","github","startup","创业",
             "云计算","cloud","云原生","devops","架构","全栈","fullstack"],
    "互联网": ["互联网","internet","产品经理","运营","web","saas","出海","growth",
               "seo","流量","用户增长","数据","产品","设计","design","ux"],
    "美妆": ["美妆","化妆","护肤","makeup","beauty","cosmetics","skincare","彩妆",
             "粉底","口红","眼影","美甲","发型","香水","fragrance"],
    "美食": ["美食","food","料理","cooking","吃货","餐厅","探店","食谱","recipe",
             "foodie","甜品","烘焙","咖啡","coffee","酒","wine"],
    "游戏": ["游戏","game","gaming","电竞","esports","主机","steam","手游",
             "独立游戏","indie game","任天堂","playstation","xbox","原神","lol"],
    "旅游": ["旅游","旅行","travel","酒店","民宿","探店","景点","攻略","数字游民",
             "背包客","环游","自驾","徒步","hiking","camping"],
    "健身": ["健身","运动","fitness","gym","workout","瑜伽","yoga","跑步",
             "马拉松","举重","crossfit","减脂","增肌","diet"],
    "财经": ["财经","投资","股票","理财","finance","investment","stock","crypto",
             "bitcoin","基金","美股","a股","量化","trading","经济","economy"],
    "教育": ["教育","学习","education","learning","课程","course","英语","留学",
             "考研","考证","技能","知识","reading","读书","写作","writing"],
}

def expand_keywords(city, topic):
    """根据城市和领域名称生成搜索关键词列表"""
    city_kw = CITY_KEYWORDS.get(city, [city.lower(), city])
    topic_kw = TOPIC_KEYWORDS.get(topic, [topic.lower(), topic])
    return city_kw, topic_kw

def match_score(profile, city_kw, topic_kw):
    """计算一个profile与目标城市/领域的匹配分数"""
    text = " ".join([
        profile.get("description", ""),
        profile.get("location", ""),
        profile.get("name", ""),
        profile.get("handle", ""),
    ]).lower()

    c_score = sum(1 for kw in city_kw if kw in text)
    t_score = sum(1 for kw in topic_kw if kw in text)

    loc_confirmed = any(kw in profile.get("location", "").lower() for kw in city_kw)

    return {
        **profile,
        "city_score": c_score,
        "topic_score": t_score,
        "total_score": c_score + t_score * 1.5,
        "location_confirmed": loc_confirmed,
        "confidence": "✅确认" if loc_confirmed else ("⚠️高概率" if c_score > 0 else "🔍待验证"),
        "matched_city_kw": [kw for kw in city_kw if kw in text][:5],
        "matched_topic_kw": [kw for kw in topic_kw if kw in text][:5],
    }

# ─── 报告输出 ──────────────────────────────────────────

def print_report(results, platform, city, topic, output_file=None):
    """格式化的终端 + JSON 报告"""
    confirmed = [r for r in results if r["confidence"] == "✅确认"]
    likely    = [r for r in results if r["confidence"] == "⚠️高概率"]
    uncertain = [r for r in results if r["confidence"] == "🔍待验证"]

    title = f"{platform} · {city} · {topic} 博主清单"
    print(f"""
╔{'═'*68}╗
║  {title}{' '*(68-len(title))}║
║  抓取时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}{' '*(43)}║
╚{'═'*68}╝
📊 总计: {len(results)} | ✅确认: {len(confirmed)} | ⚠️高概率: {len(likely)} | 🔍待验证: {len(uncertain)}
""")

    def _print_group(label, items, symbol):
        if not items:
            return
        print(f"\n{'─'*70}")
        print(f"  {symbol} {label} ({len(items)} 个)")
        print(f"{'─'*70}")
        for i, r in enumerate(items, 1):
            uid = r.get("handle", r.get("name", "N/A"))
            followers = r.get("followers", r.get("subscribers", 0))
            loc = r.get("location", "N/A")
            desc = r.get("description", "")[:120]
            print(f"\n  #{i} @{uid}")
            print(f"      👥 {followers:,} | 📍 {loc}")
            print(f"      📝 {desc}")
            if r.get("matched_city_kw"):
                print(f"      🏷️  城市线索: {', '.join(r['matched_city_kw'][:5])}")

    _print_group(f"确认在{city}的博主", confirmed, "✅")
    _print_group(f"高概率在{city}的博主", likely, "⚠️")
    _print_group("待验证的博主", uncertain[:30], "🔍")

    print(f"\n{'='*70}\n")

    if output_file:
        out = {
            "title": title,
            "timestamp": datetime.now().isoformat(),
            "platform": platform, "city": city, "topic": topic,
            "total": len(results), "confirmed": len(confirmed),
            "likely": len(likely), "uncertain": len(uncertain),
            "confirmed_list": confirmed, "likely_list": likely, "uncertain_list": uncertain,
        }
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"💾 已保存: {output_file}")

# ─── 搜索引擎建议生成 ─────────────────────────────────

def suggest_searches(platform, city, topic):
    """生成应该用 WebSearch 搜索的查询列表"""
    queries = []

    # 中文搜索
    queries.append(f"{platform} {city} {topic} 博主 推荐")
    queries.append(f"{platform} {topic} 博主 {city} 合集")
    queries.append(f"值得关注的 {platform} {topic} 账号 {city}")

    # 英文搜索
    queries.append(f"best {platform} {topic} creators in {city}")
    queries.append(f"{platform} {topic} influencers {city} list")

    # GitHub 搜索
    queries.append(f"github awesome {platform} {topic} list")

    # 综合搜索
    queries.append(f"{city} {topic} {platform} 博主 2024 2025")

    return queries

# ─── CLI 入口 ──────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(
        description="Creator Finder — 通用博主发现工具箱",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 creator_finder.py twitter --handles-file users.txt --min-followers 10000
  python3 creator_finder.py twitter --handles-file users.txt --city 杭州 --topic AI
  python3 creator_finder.py extract --url README.md --platform twitter
  python3 creator_finder.py search-suggest --platform 小红书 --city 上海 --topic 美妆
        """
    )

    sp = p.add_subparsers(dest="cmd")

    # twitter 子命令
    tw = sp.add_parser("twitter", help="批量抓取 Twitter 用户资料")
    tw.add_argument("--handles-file", required=True, help="用户名列表文件 (每行一个)")
    tw.add_argument("--min-followers", type=int, default=10000)
    tw.add_argument("--max-workers", type=int, default=10)
    tw.add_argument("--city", help="目标城市")
    tw.add_argument("--topic", help="目标领域")
    tw.add_argument("--output", help="输出 JSON 文件路径")

    # extract 子命令
    ex = sp.add_parser("extract", help="从文本/Markdown中提取平台用户名")
    ex.add_argument("--url", help="文档 URL")
    ex.add_argument("--text", help="直接传入文本")
    ex.add_argument("--platform", default="twitter", help="目标平台")
    ex.add_argument("--output", help="输出文件路径")

    # search-suggest 子命令
    ss = sp.add_parser("search-suggest", help="生成 WebSearch 搜索建议")
    ss.add_argument("--platform", required=True, help="目标平台")
    ss.add_argument("--city", required=True, help="目标城市")
    ss.add_argument("--topic", required=True, help="目标领域")

    args = p.parse_args()

    if not args.cmd:
        p.print_help()
        sys.exit(1)

    if args.cmd == "twitter":
        with open(args.handles_file) as f:
            handles = [l.strip() for l in f if l.strip()]
        results, stats = twitter_batch(handles, args.min_followers, args.max_workers)

        if args.city and args.topic:
            city_kw, topic_kw = expand_keywords(args.city, args.topic)
            results = [match_score(r, city_kw, topic_kw) for r in results]
            results.sort(key=lambda x: (x["total_score"], x["followers"]), reverse=True)

        out = args.output or f"/tmp/creator_finder_twitter_{args.city or 'all'}_{args.topic or 'all'}.json"
        print_report(results, "Twitter/X", args.city or "不限", args.topic or "不限", out)

    elif args.cmd == "extract":
        source = args.url or args.text
        if not source:
            print("❌ 需要 --url 或 --text")
            sys.exit(1)
        handles = extract_handles_from_markdown(source, args.platform)
        print(f"📋 提取到 {len(handles)} 个 {args.platform} 用户名:")
        for h in handles[:50]:
            print(f"  {h}")
        if args.output:
            with open(args.output, "w") as f:
                f.write("\n".join(handles))
            print(f"\n💾 已保存: {args.output}")

    elif args.cmd == "search-suggest":
        queries = suggest_searches(args.platform, args.city, args.topic)
        print(f"\n🔍 建议用以下查询进行 WebSearch:\n")
        for i, q in enumerate(queries, 1):
            print(f"  {i}. {q}")
        print(f"\n💡 Claude 会自动并行执行这些搜索")

if __name__ == "__main__":
    main()
