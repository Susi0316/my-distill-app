# 思想蒸馏器 · 自动化执行记录

## 2026-12-19
- 结果：成功产出，入选 2 篇（Aeon）。
  - 2026-12-19-01《确定性的来世：当 39 人赴死，信念为何没有终结》9.0 分（天堂之门邪教幸存者信念存续机制；作者 Henrick Karoliszyn，Aeon 12-17）。
  - 2026-12-19-02《AlphaFold 拿到了诺奖，却没有解决它最该解决的问题》8.6 分（预测 ≠ 理解；作者 Gregor Greslehner，Aeon 12-15）。
- 未达标候选：Doulas at the threshold 7.2、Mach vs Planck 7.4、What was coding? 7.3。
- 源可用性：Marginal Revolution 被 Cloudflare 拦截 + RSS 404；Dwarkesh 最新一期 12-02 超 1~3 日时窗。二者当日无可用内容。Aeon 日期用官方 feed.rss 的 pubDate 精确核对。
- 落盘：briefings/2026-12-19_确定性来世与预测边界.md；articles.json 前置 2 条（保留 12-18 历史条目，共 3 条）；articles.js 同步重生成。
- 校验：JSON 可解析、无 BOM、按日期降序、字段齐全；JS 数组与 JSON 等价；正文引语逐字一致。通过。
- Git：commit fe95639 "daily update 2026-12-19"，push 成功（origin 已配置）。
- 经验：inline python -c 在 bash 中因引号/转义易失败，校验脚本应写入临时 .py 再执行；articles.json 含中文弯引号与破折号，无 `</` 序列故 JS 中 `<\/` 转义计数为 0 属正常。

## 2026-12-19 18:15 重复触发（幂等检查）
- 当日产出检查三重命中：briefings/2026-12-19_确定性来世与预测边界.md 存在；articles.json 含 2 条 date=2026-12-19（01=9.0、02=8.6）；.distill_last_run.json 记 date=2026-12-19、status=done、style=A。
- 判定「今日已处理」，按第七节规则不重复抓取/提纯/写入，不执行 Git 提交。仅汇报。

## 2026-12-20 18:42 补跑（完整流程）
- 当日产出检查：briefings 无当日文件、articles.json 最新 12-19、状态文件记 12-19/done，均未记当日 → 判定「未处理」，执行完整补跑。
- 抓取：Aeon 当日无新达标文（Doulas 12-18 昨日已评 7.2，查重排除）；Dwarkesh 最新 12-03 超时窗；Marginal Revolution 本次 RSS 与正文均可抓取，12-18~12-20 有 8 篇候选。
- 入选 1 篇：2026-12-20-01《决定你能不能创业的，不是钱，是二十岁那份工作》8.8 分（Tyler Cowen 评 Chetty 等千万创始人研究；早期创业经验 > 启动资金）。
- 未达标：Teen mental health 7.3、Liability&Insurance 7.2、Teacher-facing AI 7.1、Talent spotting 7.0、Ancient Greece debt 7.0、Great Recession 6.7、Restaurant evaluation 6.5。
- 文风 C（商业/历史故事），避开昨日 D。字数：01=331、逻辑三段 244/241/257、06=248（容差校验通过），核心正文约 1344 汉字。
- 落盘：briefings/2026-12-20_缺失的创始人.md；articles.json 前置 1 条（共 6 条，保留历史）；articles.js 同步；.distill_last_run.json→style=C。
- 校验：JSON 可解析/无 BOM/日期降序/字段齐全；JS 数组与 JSON 等价；引语与正文逐字一致（去空白比对）。通过。
- Git：commit 9c38acc "daily update 2026-12-20"，push 成功（origin 已配置）。
- 经验：校验脚本比对 thesis/takeaways 需去空白（MD 分段、JSON 拼接）；分段字数易超 250，需逐段压到 ≤257；临时脚本与 __pycache__ 提交前清理。
