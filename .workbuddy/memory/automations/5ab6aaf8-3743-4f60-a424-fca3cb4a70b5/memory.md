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

## 2026-12-21 14:14 补跑（完整流程）
- 当日产出检查：briefings 无当日文件、articles.json 最新 12-20、状态文件记 12-20/done/C 未记当日 → 判定「未处理」，执行完整补跑。
- 抓取：Aeon 最新 Doulas 12-18（12-19 已评 7.2 排除）、Dwarkesh 最新 12-02 超时窗；MR 唯一未评「good food」12-20 为六条清单短文（6.8 未达标）；ACX Survey 12-18（6.5）、Stratechery 产品视频剔除、CWT 日期不可核实。第一梯队无达标新文，启用第二梯队。
- 入选 1 篇：2026-12-21-01《共情不是文明漏洞，是权力最怕的那个开关》8.7 分（Noema《The End of Empathy》，Jacob Baynham 12-17；认同门=共情开关、妖魔化→关共情→暴行、共情是可练肌肉）。注意：12-17 严格 1~3 日窗口外一天，已如实标注，按既往口径纳入。
- 未达标：good food 6.8、ACX Survey 6.5、Liberal absolutism 7.0(超时窗)。查重排除 Doulas/天堂之门/AlphaFold。
- 文风 A（智识随笔），避开昨日 C。字数：01=317、逻辑三段 238/247/223、06=215，正文合计 2379（1500~2500 内）。
- 落盘：briefings/2026-12-21_共情的开关.md；articles.json 前置 1 条（共 7 条，保留历史）；articles.js 紧凑单行同步；.distill_last_run.json→style=A。
- 校验：JSON 可解析/无 BOM/日期降序/字段齐全；JS 数组与 JSON 等价；引语逐字一致；字数达标。PASS。
- Git：commit 4252bab "daily update 2026-12-21"，push 成功（origin 已配置）。
- 经验：articles.js 历史约定为紧凑单行 JSON（separators=(',',':')）+ 单行注释，非 indent 格式；生成器用一次性脚本写 MD/JSON/JS/state 四件套并自校验，避免多处不一致；候选表日期逐条写，勿用来源映射统一值。

## 2026-12-22 21:49 补跑（完整流程）
- 当日产出检查：briefings 无当日文件、articles.json 最新 12-21、状态文件记 12-21/done/A 未记当日 → 判定「未处理」，完整补跑。
- 抓取：Aeon 两篇窗口内长文达标；Dwarkesh 最新 12-02 超时窗；MR 窗口内 8 篇短文最高 7.3 未达标。
- 入选 2 篇：2026-12-22-01《尼安德特人是一面镜子》9.1（Peter Sahlins，Aeon 12-21，科学史/身份政治）；2026-12-22-02《大脑不是计算机，是一支踩在临界点上的管弦乐队》8.4（Kringelbach & Deco，Aeon 12-22，意识科学）。
- 未达标：MR 犯罪率 7.3、Permitting Reform 7.2、教师 AI 7.1、大衰退生育 7.0、good food 6.8、餐厅评价 6.5；查重排除 Doulas；Dwarkesh 超时窗。
- 文风 C（商业/历史故事），避开昨日 A。字数：01 合计 2407、02 合计 2292，各段与 01/06 均达标（1500~2500）。
- 落盘：briefings/2026-12-22_尼安德特人的镜子.md、briefings/2026-12-22_临界点上的管弦乐队.md；articles.json 前置 2 条（共 9 条）；articles.js 同步；state→style=C。
- 校验 ALL PASS（JSON 无 BOM/降序/字段齐全/score数字；JS=JSON 且 </ 转义；MD 逐字一致；字数达标）。
- 经验：生成脚本必须幂等——更新 articles.json 前先按 date 剔除当日旧条目再前置，否则重复运行叠加当日条目（本次曾从 7 条误增至 11 条，已修正重跑）；多篇时每篇「核心认知增量」应各自撰写，勿沿用同一段。
- Git：commit ef9e064 "daily update 2026-12-22" 成功（8 files changed）；push 被拒（non-fast-forward：远程 main 含本地未集成提交），随后 git fetch 遇 SSL/TLS 握手失败，无法拉取远程更新。按规则保留本地提交、不循环重试、不 force push、不重置。建议网络恢复后手动 git pull --rebase origin main 再 git push。工作区干净。

## 2026-12-25 10:55 补跑（完整流程）
- 当日产出检查：briefings 无当日文件、articles.json 最新 12-22、状态文件记 12-22/done/C 未记当日 → 判定「未处理」，执行当日一次完整补跑（只补当日，不回溯 12-23/12-24）。
- 抓取：Aeon 12-24《What is a non-foolish risk?》全文；Dwarkesh 12-22 Sergey Levine 官方 feed.xml 完整逐字稿（约 8.3 万字符）；MR 12-22~12-24、ACX 12-23/24 正文核读。
- 入选 2 篇：2026-12-25-01《摔下去只要一秒：风险的刻度不是概率，是脆弱》9.2（Duncan Pritchard，Aeon 12-24；脆弱=风险水平、概率=风险深度）；2026-12-25-02《仿真能骗过眼睛，骗不过地板上那颗螺丝》8.9（Sergey Levine，Dwarkesh 12-22；RLHF 旧账→真实后果与部署数据飞轮）。
- 未达标/未入选：MR Gabaix 复杂性厌恶 7.7（达标但受 1~2 篇上限）、MR 劳动力市场 7.3、ACX What Child Is This 7.1、MR 杰出人物 7.0、ACX 意识难题 6.9、MR 药物发现 6.8、美食 6.6、澳洲 6.3；视频短片与链接汇总剔除。
- 文风 B（犀利播客感），避开上一记录 C。字数：01=293/233,241,232/219（核心 1657，含译文评论 2085）；02=277/229,245,242/248（核心 1783，含译文评论 2294），均在 1500~2500。引语逐字核对通过（Aeon 原文含弯引号 ’）。
- 落盘：briefings/2026-12-25_风险的刻度不是概率.md、briefings/2026-12-25_仿真骗不过那颗螺丝.md；articles.json 前置 2 条（共 11 条）；articles.js 同步；state→style=B；新增 .gitignore 排除 _tmp_*／_gen_*.py／__pycache__。
- 校验 ALL PASS（JSON 无 BOM/日期降序/字段齐全/score 数字；JS=JSON；MD 逐字一致；禁用词零命中）。
- Git：commit 297c6a3 后 git rebase origin/main 集成远程 ef427f9（12-22 曾 push 失败的那次已一并解锁），git push 成功（3355b7f）；工作区干净，12-22 遗留的推送阻塞已解除。

## 2026-12-25 22:45 选题偏好调整（用户反馈驱动）
- 用户反馈「多甄选一些国内的文章，英文翻译太拗口了」。判断成立：原【一】信息源全为英文，【三】04 默认英文原话+译文，而【三】04 本就留有中文直引通道。
- 已更新自动化 prompt：【一】改为国内中文原创深度第一梯队（晚点 LatePost、澎湃思想市场/评论/私家历史、财新、界面正午/缓存、第一财经 YiMagazine、三联生活周刊；补充腾讯研究院、文化纵横、单读、虎嗅、少数派），英文源降为第二梯队且每日最多 1 篇；硬规则为每日 1~2 篇中国内至少 1 篇，国内有 ≥7.5 分不得全选英文，英文仅在「国内无达标」或「高出国内 ≥0.8 分且主题不重叠」时入选。【三】04 中文素材直接引中文原话（JSON en 留空、zh 填原话、ref 标出处），05 评论优先中文公开来源，05/04 英文译文要求顺口、避免硬译腔。
- 实测国内源：晚点 LatePost 网页全文可抓（WebFetch）；少数派 RSS、腾讯研究院 RSS 可用；澎湃可用 WebFetch；36氪/财新/虎嗅/界面 RSS 不可直抓或需网页通道。
- 前端 index.html 04 区块适配中文原文：q.en 为空时单栏渲染中文原话、隐藏「中文译文」与英文按钮，保留中英对照卡片历史渲染不变；node --check 通过。
- 今日已交付两篇英文文章不改动（幂等与不修改历史文章规则），新偏好自下一篇生效；当日核读的晚点《消费税后移》9.0、《物理世界的 Coding 时刻》8.6、《自动驾驶还会怎样进化》8.0 作为国内候选参考。
