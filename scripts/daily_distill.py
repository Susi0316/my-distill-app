#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全球前沿思想蒸馏器 · 云端执行脚本 (GitHub Actions)

设计约束：
- 仅使用 Python 标准库，云端无需 pip install。
- 密钥只从环境变量读取 (LLM_API_KEY / LLM_BASE_URL / LLM_MODEL)，严禁写入源码或仓库。
- 抓取第一梯队源最近 3 日内容 -> LLM 打分 -> >=7.5 分进入六模块提纯 -> 更新 articles.json / articles.js / briefings/。
- 无达标内容时不写任何文件，交由工作流跳过 commit。
- 支持 --dry-run：只抓取候选并打印，不调用 LLM、不写文件，用于首次连通性测试。
"""

import json
import os
import re
import sys
import time
import html as html_mod
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(os.environ.get("DISTILL_ROOT", str(Path(__file__).resolve().parents[1])))
DATA_DIR = ROOT / "data"
BRIEF_DIR = ROOT / "briefings"
ARTICLES_JSON = DATA_DIR / "articles.json"
ARTICLES_JS = DATA_DIR / "articles.js"

BEIJING = timezone(timedelta(hours=8))
MAX_AGE_DAYS = 3
THRESHOLD = 7.5
MAX_PICK = 2
TIMEOUT = 25
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# 第一梯队：每次优先抓取；第二梯队：主力无高分时补充
TIER1 = [
    {"name": "Aeon", "feed": "https://aeon.co/feed.rss"},
    {"name": "Dwarkesh Podcast", "feed": "https://www.dwarkesh.com/feed"},
    {"name": "Marginal Revolution", "feed": "https://marginalrevolution.com/feed"},
]
TIER2 = [
    {"name": "Noema Magazine", "feed": "https://www.noemamag.com/feed/"},
    {"name": "Conversations with Tyler", "feed": "https://conversationswithtyler.com/feed/"},
    {"name": "Works in Progress", "feed": "https://worksinprogress.co/rss"},
    {"name": "Astral Codex Ten", "feed": "https://astralcodexten.substack.com/feed"},
    {"name": "Stratechery", "feed": "https://stratechery.com/feed/"},
]

COMMENT_GROUPS = ["学术界视角", "行业领袖视角", "读者热评"]


def log(msg):
    print(msg, flush=True)


def http_get(url, timeout=TIMEOUT):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/rss+xml, application/xml, text/xml, text/html, */*",
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return raw


def parse_date(value):
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(BEIJING)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(value[:25], fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(BEIJING)
        except Exception:
            continue
    return None


def strip_html(fragment):
    if not fragment:
        return ""
    text = re.sub(r"<script[\s\S]*?</script>", " ", fragment, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html_mod.unescape(text)).strip()


class TextExtractor(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "aside", "form"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip_depth += 1
        elif tag in {"p", "h1", "h2", "h3", "blockquote", "li"} and self.skip_depth == 0:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.parts.append(data)

    def text(self):
        raw = "".join(self.parts)
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in raw.split("\n")]
        return "\n".join(ln for ln in lines if ln)


def fetch_article_text(url, limit=28000):
    try:
        raw = http_get(url)
        charset = "utf-8"
        head = raw[:1200].decode("latin-1", "ignore")
        m = re.search(r'charset=["\']?([\w-]+)', head, re.I)
        if m:
            charset = m.group(1)
        text = raw.decode(charset, "ignore")
        parser = TextExtractor()
        parser.feed(text)
        out = parser.text()
        return out[:limit] if out else strip_html(text)[:limit]
    except Exception as exc:
        log(f"  [warn] 正文抓取失败 {url}: {exc}")
        return ""


def parse_feed(source, cutoff):
    """返回该来源最近 MAX_AGE_DAYS 日的条目列表。"""
    url = source["feed"]
    items = []
    try:
        raw = http_get(url)
        root = ET.fromstring(raw)
    except Exception as exc:
        log(f"  [warn] 源不可达或解析失败 {source['name']} ({url}): {exc}")
        return items

    nodes = root.findall(".//item")
    if not nodes:
        ns = {"a": "http://www.w3.org/2005/Atom"}
        nodes = root.findall(".//a:entry", ns)

    for node in nodes:
        def child(tag, ns_prefix=""):
            el = node.find(f"{ns_prefix}{tag}") if ns_prefix else node.find(tag)
            return (el.text or "").strip() if el is not None else ""

        title = child("title") or child("title", "{http://www.w3.org/2005/Atom}")
        link = child("link")
        if not link:
            le = node.find("link")
            if le is not None:
                link = le.get("href", "")
        pub_raw = child("pubDate") or child("published", "{http://www.w3.org/2005/Atom}") \
            or child("updated", "{http://www.w3.org/2005/Atom}")
        summary = child("description") or child("summary", "{http://www.w3.org/2005/Atom}")

        published = parse_date(pub_raw)
        if published is None or published < cutoff:
            continue
        if not title or not link.startswith("http"):
            continue
        items.append({
            "title": strip_html(title),
            "url": link,
            "published": published.strftime("%Y-%m-%d"),
            "published_dt": published.isoformat(),
            "summary": strip_html(summary)[:1200],
            "source": source["name"],
        })
    return items


def load_existing():
    if not ARTICLES_JSON.exists():
        return []
    try:
        data = json.loads(ARTICLES_JSON.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception as exc:
        log(f"[warn] 读取现有 articles.json 失败，按空数组处理: {exc}")
        return []


def dedupe(candidates, existing):
    seen_urls = {str((a.get("source") or {}).get("url", "")).strip() for a in existing}
    seen_titles = {re.sub(r"\W+", "", str(a.get("title", ""))).lower() for a in existing}
    out = []
    for c in candidates:
        if c["url"] in seen_urls:
            continue
        key = re.sub(r"\W+", "", c["title"]).lower()
        if key in seen_titles:
            continue
        seen_urls.add(c["url"])
        seen_titles.add(key)
        out.append(c)
    return out


def llm_chat(messages, api_key, base_url, model, max_tokens=4000, retries=2):
    endpoint = base_url.rstrip("/")
    if not endpoint.endswith("/chat/completions"):
        endpoint += "/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }).encode("utf-8")
    req = urllib.request.Request(endpoint, data=payload, headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }, method="POST")
    last_err = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = json.loads(resp.read().decode("utf-8", "ignore"))
            content = body["choices"][0]["message"]["content"]
            return content
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "ignore")[:300]
            last_err = f"HTTP {exc.code}: {detail}"
            if exc.code in (401, 403, 404, 422):
                break
        except Exception as exc:
            last_err = str(exc)
        if attempt < retries:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"LLM 请求失败：{last_err}")


def parse_json_loose(text):
    if not text:
        raise ValueError("空响应")
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("["), cleaned.rfind("]")
    obj_start, obj_end = cleaned.find("{"), cleaned.rfind("}")
    if start >= 0 and end > start and (obj_start < 0 or start < obj_start):
        return json.loads(cleaned[start:end + 1])
    if obj_start >= 0 and obj_end > obj_start:
        return json.loads(cleaned[obj_start:obj_end + 1])
    raise ValueError("响应中未找到 JSON 数组或对象")


def build_scoring_prompt(candidates):
    lines = []
    for i, c in enumerate(candidates):
        lines.append(
            f"[{i}] 标题：{c['title']}\n    来源：{c['source']}｜发布：{c['published']}\n"
            f"    摘要：{c['summary'][:500]}"
        )
    return [
        {"role": "system", "content": (
            "你是全球前沿思想的严格编辑。评分口径（满分10分）：反常识性25%、因果链强度25%、"
            "概念与机制增量20%、证据密度15%、现实解释力15%。直接剔除常规新闻、产品通稿、情绪宣泄、"
            "访谈寒暄与大众熟知陈词滥调。只有综合分≥7.5才值得深度研读。宁缺毋滥，不为凑数抬高分数。"
            "只输出 JSON 数组，不要任何解释文字，格式：[{\"index\":0,\"score\":8.8,\"reason\":\"...\"}]，"
            "score 为数字，reason 不超过40字。"
        )},
        {"role": "user", "content": "候选清单：\n" + "\n".join(lines)},
    ]


def build_refine_prompt(candidate, full_text):
    return [
        {"role": "system", "content": (
            "你是思想编辑与智库研究员，风格对标《经济学人》书评与顶级战略简报。严守事实边界："
            "只基于提供的原文内容提炼，严禁编造数据、人名、引文或评论；不确定处明确标注。"
            "外部评论若原文未提供，必须标注“［公开讨论补充·评述对象为XXX，非本文专评］”。"
            "中文书面语，专业、平实、精准、克制；不用营销号语气与空洞套话；尽量不用“不是……而是……”句式。"
            "只输出一个 JSON 对象，不要任何解释文字与代码围栏。"
        )},
        {"role": "user", "content": (
            f"请将以下文章提纯为深度研读简报 JSON。\n"
            f"标题：{candidate['title']}\n来源：{candidate['source']}｜日期：{candidate['published']}\n"
            f"链接：{candidate['url']}\n\n===== 原文 =====\n{full_text[:24000]}\n\n===== 要求 =====\n"
            "JSON 字段严格如下（字段名不得改动）：\n"
            "title(主标题,有认知张力), subtitle(一句话点破核心因果), readTime(如\"12 分钟\"), "
            "tags(2-3个字符串数组), thesis(01主旨,250-350字完整段落), "
            "logicSteps(3个对象:{step:\"01/02/03\",label:\"观察与前提/核心推演/最终结论\",content:150-250字}), "
            "evidence(2-3个对象:{title,detail:详实背景与数据}), "
            "quotes(2个对象:{en英文原文,zh精准译文,ref出处}), "
            "comments(3个对象:{type取学术界视角/行业领袖视角/读者热评之一,author来源身份,text}), "
            "takeaways(06现实启发,150-250字)。"
        )},
    ]


def validate_article(obj, article_id, date_str, candidate, score):
    required = ["title", "subtitle", "readTime", "tags", "thesis", "logicSteps",
                "evidence", "quotes", "comments", "takeaways"]
    missing = [k for k in required if k not in obj]
    if missing:
        raise ValueError(f"缺少字段: {missing}")
    if not isinstance(obj["logicSteps"], list) or len(obj["logicSteps"]) != 3:
        raise ValueError("logicSteps 必须为 3 条")
    if not isinstance(obj["evidence"], list) or not (2 <= len(obj["evidence"]) <= 3):
        raise ValueError("evidence 必须为 2-3 条")
    if not isinstance(obj["quotes"], list) or len(obj["quotes"]) != 2:
        raise ValueError("quotes 必须为 2 条")
    if not isinstance(obj["comments"], list) or not obj["comments"]:
        raise ValueError("comments 不能为空")
    for c in obj["comments"]:
        if c.get("type") not in COMMENT_GROUPS:
            c["type"] = "读者热评"
    return {
        "id": article_id,
        "date": date_str,
        "score": score,
        "readTime": str(obj["readTime"]),
        "tags": [str(t) for t in obj["tags"]][:3],
        "title": str(obj["title"]),
        "subtitle": str(obj["subtitle"]),
        "source": {
            "author": candidate["source"],
            "publication": candidate["source"],
            "url": candidate["url"],
        },
        "thesis": str(obj["thesis"]),
        "logicSteps": [
            {"step": str(s.get("step", str(i + 1).zfill(2))),
             "label": str(s.get("label", "")), "content": str(s.get("content", ""))}
            for i, s in enumerate(obj["logicSteps"])
        ],
        "evidence": [
            {"title": str(e.get("title", "")), "detail": str(e.get("detail", ""))}
            for e in obj["evidence"]
        ],
        "quotes": [
            {"en": str(q.get("en", "")), "zh": str(q.get("zh", "")),
             "ref": str(q.get("ref", "[原文未提供具体出处]"))}
            for q in obj["quotes"]
        ],
        "comments": [
            {"type": c["type"], "author": str(c.get("author", "")),
             "text": str(c.get("text", ""))}
            for c in obj["comments"]
        ],
        "takeaways": str(obj["takeaways"]),
    }


def write_outputs(new_articles, existing, scored_all, date_str):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BRIEF_DIR.mkdir(parents=True, exist_ok=True)

    merged = new_articles + existing
    ARTICLES_JSON.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    js = ("/* Auto-generated from data/articles.json for file:// fallback. Do not edit by hand. */\n"
          "window.__DISTILL_ARTICLES__ = "
          + json.dumps(merged, ensure_ascii=False, indent=2).replace("</", "<\\/")
          + ";\n")
    ARTICLES_JS.write_text(js, encoding="utf-8", newline="\n")

    # 简报 Markdown（前置打分门 + 六模块 + 核验注记）
    rows = "\n".join(
        f"| {s['title']} | {s['source']} · {s['published']} | {s['score']} | "
        f"{'入选' if s['score'] >= THRESHOLD else '未达标'} |"
        for s in scored_all
    )
    parts = [f"# 全球前沿思想蒸馏简报｜{date_str}\n", "## 前置打分门\n",
             "| 候选内容 | 来源 / 日期 | 评分 | 判定 |\n| --- | --- | --- | --- |\n", rows, "\n"]
    for a in new_articles:
        parts.append(f"\n---\n\n# {a['title']}\n\n**副标题**：{a['subtitle']}\n\n")
        parts.append(f"- 来源：{a['source']['author']}｜{a['source']['publication']}｜{a['date']}\n"
                     f"- 原文：{a['source']['url']}\n- 标签：{' / '.join(a['tags'])}\n"
                     f"- 评分：{a['score']} / 10｜预计研读 {a['readTime']}\n")
        parts.append("\n## 01 主旨与问题意识\n\n" + a["thesis"] + "\n")
        parts.append("\n## 02 深度逻辑拆解\n")
        for s in a["logicSteps"]:
            parts.append(f"\n**阶段 {s['step']}：{s['label']}**\n\n{s['content']}\n")
        parts.append("\n## 03 详实论据与案例\n")
        for e in a["evidence"]:
            parts.append(f"\n**{e['title']}**\n\n{e['detail']}\n")
        parts.append("\n## 04 精彩原文\n")
        for q in a["quotes"]:
            parts.append(f"\n> {q['en']}\n>\n> {q['zh']}\n>\n> 出处：{q['ref']}\n")
        parts.append("\n## 05 精选外部评论\n")
        for c in a["comments"]:
            parts.append(f"\n**[{c['type']}] {c['author']}**\n\n{c['text']}\n")
        parts.append("\n## 06 现实启发与行动锚点\n\n" + a["takeaways"] + "\n")
    parts.append("\n---\n\n### 核验注记\n\n"
                 "本简报由云端自动蒸馏流程生成：候选取自所列信息源最近 3 日内容，"
                 "按既定评分口径筛选，正文提纯严格依据抓取原文；外部评论若标注“公开讨论补充”，"
                 "其评述对象为关联专著或作者核心研究，非本文专评。事实与数据请以原文为准。\n")
    slug = re.sub(r"[^\w\u4e00-\u9fff]+", "_", new_articles[0]["title"])[:24].strip("_")
    brief_path = BRIEF_DIR / f"{date_str}_{slug}.md"
    brief_path.write_text("".join(parts), encoding="utf-8", newline="\n")
    return brief_path


def main():
    dry_run = "--dry-run" in sys.argv
    now = datetime.now(BEIJING)
    today = now.strftime("%Y-%m-%d")
    cutoff = now - timedelta(days=MAX_AGE_DAYS)

    log(f"=== 全球前沿思想蒸馏器 · {today} {now.strftime('%H:%M')} (北京时间) ===")
    log(f"模式：{'DRY-RUN（仅抓取，不调用 LLM、不写文件）' if dry_run else 'LIVE'}")

    candidates = []
    for source in TIER1:
        log(f"抓取第一梯队：{source['name']} ...")
        candidates.extend(parse_feed(source, cutoff))

    existing = load_existing()
    candidates = dedupe(candidates, existing)
    log(f"第一梯队去重后候选：{len(candidates)} 条")

    if not candidates and not dry_run:
        log("第一梯队无候选，尝试第二梯队 ...")
        for source in TIER2:
            log(f"抓取第二梯队：{source['name']} ...")
            candidates.extend(parse_feed(source, cutoff))
        candidates = dedupe(candidates, existing)
        log(f"补充后候选：{len(candidates)} 条")

    if not candidates:
        log("今日无可用候选（源不可达或全部重复），建议跳过。")
        return 0

    for i, c in enumerate(candidates):
        log(f"  [{i}] {c['published']} · {c['source']} · {c['title']}")

    if dry_run:
        log("\nDRY-RUN 完成：抓取与去重正常，未调用 LLM。")
        return 0

    api_key = os.environ.get("LLM_API_KEY", "").strip()
    base_url = os.environ.get("LLM_BASE_URL", "").strip()
    model = os.environ.get("LLM_MODEL", "").strip()
    if not api_key:
        log("[error] 未配置 LLM_API_KEY（GitHub Secrets），无法打分提纯。")
        return 2
    if not base_url or not model:
        log("[error] 未配置 LLM_BASE_URL / LLM_MODEL（GitHub Secrets），无法打分提纯。")
        return 2

    log("\n调用 LLM 打分 ...")
    scoring = llm_chat(build_scoring_prompt(candidates), api_key, base_url, model, max_tokens=2000)
    raw_scores = parse_json_loose(scoring)
    scored = []
    for item in raw_scores:
        try:
            idx = int(item["index"])
            if 0 <= idx < len(candidates):
                scored.append({
                    **candidates[idx],
                    "score": round(float(item["score"]), 1),
                    "reason": str(item.get("reason", "")),
                })
        except Exception:
            continue
    scored.sort(key=lambda x: x["score"], reverse=True)
    for s in scored:
        log(f"  评分 {s['score']:.1f} · {s['reason']} · {s['title']}")

    passed = [s for s in scored if s["score"] >= THRESHOLD][:MAX_PICK]
    if not passed:
        log(f"\n今日无高价值增量内容（最高 {scored[0]['score'] if scored else 'N/A'} 分 < {THRESHOLD}），建议跳过。")
        return 0

    log(f"\n入选 {len(passed)} 篇，开始抓取正文并提纯 ...")
    new_articles = []
    today_count = sum(1 for a in existing if str(a.get("date")) == today)
    for rank, cand in enumerate(passed):
        log(f"  提纯 [{rank + 1}] {cand['title']} ...")
        full_text = fetch_article_text(cand["url"])
        if not full_text:
            log(f"  [warn] 正文为空，跳过该篇：{cand['title']}")
            continue
        refined = llm_chat(build_refine_prompt(cand, full_text), api_key, base_url,
                           model, max_tokens=6000)
        obj = parse_json_loose(refined)
        article_id = f"{today}-{today_count + rank + 1:02d}"
        try:
            article = validate_article(obj, article_id, today, cand, cand["score"])
        except ValueError as exc:
            log(f"  [warn] 结构校验失败，跳过该篇：{exc}")
            continue
        new_articles.append(article)

    if not new_articles:
        log("提纯后无有效文章，建议跳过。")
        return 0

    # 记录全部候选评分供核验注记使用
    for a in new_articles:
        a["_scored_all"] = scored
    scored_all = new_articles[0].pop("_scored_all")

    brief_path = write_outputs(new_articles, existing, scored_all, today)
    log("\n=== 完成 ===")
    for a in new_articles:
        log(f"  入库 {a['id']} · {a['score']} · {a['title']}")
    log(f"  数据：{ARTICLES_JSON.relative_to(ROOT)} / {ARTICLES_JS.relative_to(ROOT)}")
    log(f"  简报：{brief_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
