# Interview stories

Cases from this project worth telling in interviews. Each case has: what happened, where it
sits in the project, a Chinese version, an English version (full STAR and a 2-minute spoken
version), and likely follow-up questions. All numbers are real project data; results that
have not been measured yet are marked as such.

After the cases, "Diagram: how Ask AI is evaluated" is a picture of the Ask AI evaluation
system (dev and test flows) with a bilingual explanation.

The appendix at the end, "How the classifier was built: the full record", lists every prompt
version, run, scoring change and answer-key change behind cases 3–6, so the numbers in the
cases can be traced later.

| # | Case | Project stage | Skills it shows | Added |
| --- | --- | --- | --- | --- |
| 1 | When clustering didn't find the categories, product judgment did | Category list (PRD §5.4) | Embeddings, clustering, prompt iteration, taxonomy design, product judgment | Nov 2, 2026 |
| 2 | One mistranslated word, and choosing a model by the cost of its errors | Evaluation set (PRD §6) | Data quality checks, model selection, error analysis, eval hygiene | Nov 2, 2026 |
| 3 | Hand-labeling turned fuzzy boundaries into written rules | Evaluation set (PRD §6) | Labeling guidelines, domain judgment, actionability, eval hygiene | Nov 2, 2026 |
| 4 | Measure before you trust a score: confounding, noise and self-consistency | Classification experiments (PRD §6) | Experiment design, noise measurement, label bias, honest reporting | Nov 3, 2026 |
| 5 | When the model is inconsistent, check your rules first | Classification prompt (PRD §5.5) | Prompt review, rule conflicts, taxonomy pruning, restraint | Nov 3, 2026 |
| 6 | A stronger model as labeler, and scoring only what the text can tell | Test set v2 (PRD §6) | LLM-as-labeler calibration, correlated errors, review design, metric definition | Nov 4, 2026 |
| 7 | Choosing the summary model when the judge and the scores both said "tie" | Summary model choice (PRD §6) | LLM-as-judge calibration, generated-text evaluation, deciding by error cost, honest limits | Nov 5, 2026 |
| 8 | A prompt fix that made things worse, and keeping only the parts that worked | Summary prompt (PRD §5.6) | Prompt iteration, regression checks, reading full output, rolling back | Nov 7, 2026 |
| 9 | From an "AI-looking" mockup to a design system, and keeping design decisions from getting lost | Dashboard design (PRD §5.8) | Design systems, accessibility (contrast), product judgment on UI, decision records | Nov 7, 2026 |
| 10 | An AI design critique, and turning my taste into written standards | Dashboard design (PRD §5.8) | AI-assisted design critique, copy governance, product judgment, design standards | Nov 11, 2026 |
| 11 | The model can only choose from what you show it | Ask AI answer prompt (Ask AI PRD) | Prompt iteration, context design (descriptions like tool descriptions), error analysis, checking keys and questions | Dec 1, 2026 |
| 12 | Dropping RAG: decide first whether every question needs the knowledge | Ask AI sources (Ask AI PRD) | RAG judgment, chunking, retrieval evaluation, context design, honest A/B reporting | Dec 1, 2026 |
| 13 | Faithfulness from 73% to 93% on the test set: a judge, a prompt, a model swap that didn't help, and a Haiku checker that needed its own guards | Ask AI evaluation (dev and test) | LLM-as-judge calibration, Batch API, error-driven prompt rules, model comparison, self-check step, code guards, setting targets before the test | Dec 2, 2026 (test result Dec 3) |

---

## Case 1: When clustering didn't find the categories, product judgment did

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Hold out a test set | 80 reviews set aside before any category work, so categories are never tuned on grading data | 30 rated 1–3★, 50 rated 4–5★ |
| 2. Split reviews into problem snippets | Haiku turns each review into one short English sentence per problem, dropping praise | 526 reviews → 200 snippets; prompt v1 → v2 cut over-splitting from 39 to 27 snippets on the same 20 reviews |
| 3. Embed and cluster | Local multilingual sentence-transformer model (`paraphrase-multilingual-MiniLM-L12-v2`) turns each snippet into a vector; HDBSCAN and k-means tried | HDBSCAN: one blob or ~75% noise. k-means: silhouette ~0.1 for every k from 6 to 18, no best k |
| 4. Use clusters as a draft | Kept k=12 for reviewability; Sonnet drafted names and flagged mixed or overlapping clusters | e.g. support split across two clusters; one cluster mixed counterfeit flags, shipping and wrong-language pages |
| 5. Change the axis | Dropped "plugin issue vs not a plugin issue"; reorganized by business line, matching team ownership | 4 areas: Marketing, TikTok Shop, App & account setup, General |
| 6. Write edge cases as rules | Support goes to the area it is about; catalog sync and account denials with no sign of ads default to Shop; no-information problems are ignored | Haiku area assignment v1 → v2 fixed "influencer samples" landing in Marketing because of the word "marketing" |
| 7. Design where data is thin | Marketing categories defined top-down from feature areas | Only 11 Marketing snippets |
| 8. Freeze | Versioned v1 list with definitions, examples and placement rules (now `docs/categories_v2.md`) | 19 categories; ~$0.15 API cost for the whole phase |

Not yet measured: classifier accuracy against the taxonomy (next step: hand-labeled evaluation
set, experiment C1).

### Where it sits in the project

```
Fetch reviews → [Build category list] → Hand-label eval set → Classify (Haiku, C1–C3) → Summaries (Sonnet/Haiku) → Dashboard
                  ▲ this case
```

The category list is the foundation: classification, period summaries, dashboard sections and
evaluation labels all use it. Clustering was only ever meant for this one-time discovery step;
ongoing labeling was always planned for Haiku. Embeddings may come back later for picking
similar labeled examples (PRD Nice to have, dynamic few-shot).

### 中文版

**背景（Situation）**
我做了一个 LLM 流水线，监控 TikTok 在 Shopify 应用商店里那个 app 的商家评论。这个 app 有约 16,000 条公开评论，目标是做一个仪表盘，每两周告诉 PM 哪些问题在激增、哪些在反复出现。第一个设计难题是问题分类：每条评论应该被分进哪些类别？

**任务（Task）**
我希望分类来自数据，而不是我的主观假设。所以计划是自下而上：先让评论自己说明有哪些问题，再把这些主题整理成固定的类别列表，以后每期由分类模型（Claude Haiku）照着打标。

**行动（Action）**
1. **先把数据处理成能聚类的样子。** 一条评论经常同时提到几个问题，比如"订单不同步，客服也解决不了"。所以我先用 Haiku 把每条评论拆成"一个问题一句英文短句"，去掉夸奖和空泛的抱怨。第一版提示词拆得太碎，一条评论拆出 9 句，大多是同一个问题的重复。我收紧了规则（"一个问题和它的后果算一条"），同样 20 条评论从 39 句降到 27 句。最终从 526 条评论里得到 200 个问题片段。在这一切之前，我先留出了 80 条测试集，保证类别不会贴合将来用来打分的数据。
2. **尝试无监督聚类。** 我用一个在本地运行的多语言 sentence-transformer 模型把每个片段转成向量（意思相近的句子，向量位置也相近），然后试了两种聚类方法：
   - **HDBSCAN**（基于密度）要么把大部分片段塞进一个大组，要么把四分之三标成噪声。
   - **k-means** 也分不清楚：k 从 6 到 18，轮廓系数（silhouette，1 代表完全分开，0 代表互相重叠）一直在 0.1 左右，找不到最佳的 k。

   看了分组内容后原因很清楚：客服抱怨被拆进了两个组，还有一个组混着假货误判、物流选项和语言显示错误。这些话题本来就互相交叉，200 个短句也不够让几何距离把它们分开。
3. **把聚类结果当草稿，而不是答案。** 我保留了 k=12 的分组，选这个数是为了方便人工审阅，不是按分数选的。让 Claude Sonnet 给每组起草名字和定义，并标出混杂或重叠的组。这样一堆向量就变成了人几分钟就能看完的草稿。
4. **改变结构的产品决定。** 审阅草稿时我意识到，原来"是不是插件技术问题"的划分方式是错的：商家不会这么区分，而看仪表盘的 PM 需要知道问题归哪个团队管。所以我改成按业务线组织，对应团队的分工：
   - **Marketing：** pixel、广告商品目录、广告系列。
   - **TikTok Shop：** 商家验证、商品上架、同步、回款。
   - **App & account setup：** 安装、账号关联等两边共用的基础功能。
   - **General：** 看不出上下文的抱怨。
5. **把产品判断写成明确的规则。** 难点在边界情况，而这些是产品决定，不是模型决定。比如：
   - 客服抱怨归到它所针对的大类，没上下文的进 General。
   - 看不出是广告还是开店的商品同步，默认归 Shop，因为数据里绝大多数是 Shop。
   - 信息太少的问题直接忽略，不硬塞进某个类别。

   我让 Haiku 结合整条评论给每个片段分大类。第一版把"推商家给达人免费寄样"分进了 Marketing，只因为商家用了 "marketing" 这个词，加一条规则就修好了。
6. **数据少的地方靠设计。** Marketing 只有 11 个片段，聚类没有意义，所以我按产品的功能领域自上而下定义了它的类别。

**结果（Result）**
- **冻结了 v1 分类：** 4 个大类、19 个类别，每个都有定义、例子和归类规则。分类有版本号，任何修改都要重跑评估。
- **成本：** 整个分类阶段的 API 花费约 $0.15。
- **下一步：** 用人工标注的评估集来测 Haiku 分类的准确率，以召回率（recall）为主要指标，因为漏掉的问题永远到不了 PM 眼前。

**收获**
Embedding 和聚类擅长告诉你数据里有什么，但不擅长决定产品团队应该怎么看这些数据。算法衡量的是两句话像不像；有用的分类回答的是"这个问题归谁管、他们会怎么处理"，这是产品判断。模型的正确用法是加速我的判断，而不是替代它。

**两分钟口述版（中文）**
> "做问题分类时，我先试了数据驱动的方法：用 LLM 把评论拆成一个问题一句话，用一个小型多语言模型转成向量，再做聚类。结果 HDBSCAN 塌成一个大组，k-means 不管 k 取多少，轮廓系数都在 0.1 左右。分组很混乱，比如客服抱怨被拆进两个组。所以我把聚类结果当草稿用：让 Claude 起草名字、标出混杂的组。然后做了关键决定：放弃'是不是插件问题'这个划分，改成按业务线组织，也就是 Marketing、TikTok Shop 和共用的账号设置，因为这对应问题该由哪个团队修。边界情况我写成了明确的规则让分类模型照着执行，并且在测量任何指标之前，先冻结了一个有版本号的 19 类列表。"

### English version

**Situation**
I built an LLM pipeline to monitor merchant feedback on TikTok's Shopify app. The app has about 16,000 public reviews. The goal was a dashboard that tells PMs which issues are spiking or recurring, every two weeks. The first design problem was the issue taxonomy: which categories should every review be sorted into?

**Task**
I wanted the taxonomy to come from the data, not from my assumptions. So the plan was bottom-up: let the reviews show what problems exist, then turn those themes into a fixed category list that a classifier (Claude Haiku) could apply every period.

**Action**
1. **Making the data clusterable.** A single review often mentions several problems, like "orders don't sync, and support can't help". So I first used Haiku to split each review into one short English snippet per problem, dropping praise and vague complaints. My first prompt over-split: one review produced nine snippets, mostly restating one problem. I tightened the instructions ("a problem and its consequences are one item"), and the same 20 reviews went from 39 snippets to 27. That left 200 problem snippets from 526 reviews. Before any of this, I held out an 80-review test set, so the categories would never be tuned on the data used to grade the classifier later.
2. **Trying the unsupervised route.** I embedded the snippets with a small multilingual sentence-transformer model running locally, so each snippet became a vector where similar meanings sit close together. Then I tried two clustering methods:
   - **HDBSCAN**, a density-based method, either put most snippets into one giant cluster or labeled three-quarters of them as noise.
   - **k-means** never separated cleanly. The silhouette score stayed around 0.1 for every k from 6 to 18 (1 means perfectly separated, 0 means overlapping), with no clear best k.

   When I read the clusters, the cause was clear. Support complaints were split across two clusters. One cluster mixed counterfeit flags, shipping options and wrong-language pages. The topics genuinely overlap in this data, and 200 short sentences aren't enough for geometry to sort them out.
3. **Treating clusters as a draft, not an answer.** I kept a k=12 clustering, chosen for reviewability rather than by the score. I had Claude Sonnet draft a name and definition for each cluster, and flag clusters that looked mixed or overlapping. This turned a pile of vectors into something a human could review in minutes.
4. **The product decision that changed the structure.** Reviewing the drafts, I realized the original framing, "plugin technical issue vs. not a plugin issue", was the wrong axis. Merchants don't separate those, and the PM reading the dashboard needs to know which team owns a problem. So I reorganized everything by business line, which mirrors team ownership:
   - **Marketing:** pixel, ads catalog, campaigns.
   - **TikTok Shop:** seller verification, listings, sync, payouts.
   - **App & account setup:** shared plumbing like installs and account linking.
   - **General:** complaints with no context.
5. **Encoding judgment as explicit rules.** The hard part was edge cases, and those are product calls, not model calls. Examples:
   - A support complaint belongs to whatever area it's about, and support with no context goes to General.
   - Catalog sync with no sign of ads defaults to Shop, because Shop dominates the data.
   - A review with too little information is ignored rather than forced into a bucket.

   I had Haiku assign each snippet to an area using the full review as context. Its first pass put "pushes merchants to give free samples to influencers" under Marketing just because the merchant used the word "marketing". One added rule fixed that.
6. **Designing where the data is thin.** Marketing had only 11 snippets, too few for any clustering to mean something. So I defined its categories top-down from the product's feature areas instead of forcing the algorithm.

**Result**
- **A frozen v1 taxonomy:** 19 categories under 4 areas, each with a definition, example reviews and placement rules. It's versioned, so any change means re-running the evaluation.
- **Cost:** about $0.15 in API calls for the whole taxonomy phase.
- **Next step:** a hand-labeled evaluation set to measure the Haiku classifier against it, with recall as the primary metric, because a missed issue never reaches the PM.

**What I learned**
Embeddings and clustering are good at showing you what's in the data. They are not good at deciding how a product team should see it. The algorithm measures how similar two sentences are. The useful taxonomy is about who owns the problem and what they would do about it, and that's a product decision. The right use of the model was to speed up my judgment, not replace it.

**2-minute spoken version**
> "For the issue taxonomy, I first tried a data-driven approach: I used an LLM to split reviews into one snippet per problem, embedded them with a small multilingual model, and clustered them. HDBSCAN collapsed into one blob, and k-means had a silhouette around 0.1 at every k. The clusters were mixed, for example support complaints split across two groups. So I used the clusters as a draft instead: Claude drafted names and flagged mixed groups. Then I made the real call, which was to drop the 'plugin vs. non-plugin' framing and organize by business line, Marketing, TikTok Shop and shared setup, because that maps to which team owns the fix. I wrote the ambiguous cases down as explicit rules the classifier follows, and froze a versioned list of 19 categories before measuring anything."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why not tune the clustering further, or get more data? | The low silhouette was consistent across every k and both methods, so the problem was the data, not the settings. Topics genuinely overlap. More tuning would only make clusters look cleaner, not more useful. | 两种方法、所有 k 值分数都一样低，说明是数据本身话题交叉，不是参数没调好。继续调参只会让分组看起来更整齐，不会更有用。 |
| How do you know your categories are right? | I don't yet. That's why the list is frozen and versioned, and the next step is a hand-labeled evaluation set. If labelers often can't tell two categories apart, I merge or redefine them before blaming the model. | 现在还不知道，所以才冻结并加版本号，下一步用人工标注来检验。如果标注时经常分不清两个类别，就先合并或重新定义类别，而不是先怪模型。 |
| Isn't hand-defining categories just your bias? | The categories are grounded in 200 real snippets, and every one is traceable to source reviews. The judgment is in the structure and the edge cases. The test set was held out before clustering, so the categories were never fitted to the reviews used to grade the classifier. | 类别来自 200 个真实片段，每个都能追溯到原评论；人的判断用在结构和边界规则上。测试集在聚类前就留出来了，类别从没贴合过打分用的数据。 |
| Why Haiku for labeling instead of the embedding model? | The embedding model only measures similarity. It can't follow rules like "decide the area from context" or "support with no context goes to General". Haiku follows written definitions and translates in the same call. | 小模型只能判断"像不像"，理解不了"看上下文定大类"这种规则；Haiku 能照着写好的定义判断，还能顺便翻译。 |

---

## Case 2: One mistranslated word, and choosing a model by the cost of its errors

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Need | The owner hand-labels 200 evaluation reviews; about a quarter are not in English, so the label sheet needs English translations | 200 reviews (120 dev + 80 test), 54 non-English, 13 languages |
| 2. Keep labels independent | Translation-only call: the model is never asked whether a review has a problem or which category fits, so it cannot steer the human labels | — |
| 3. Cheapest model first | Haiku with low effort translated all 200 | Most translations fine |
| 4. Spot-check finds a label-flipping error | Italian "Non importa più le informazioni dei clienti" came back as "Customer information no longer matters"; it means "It no longer imports customer information". A data-sync bug read as an opinion | 1 error found by reading a sample of 8 |
| 5. Try to fix it cheaply | Added app context to the prompt, an explicit hint about "importa", and medium effort | Same mistranslation; did fix two smaller issues (a "Spanish" review that was Italian, "booooooo" marked as an unknown language) |
| 6. Switch model for this step | Sonnet with the same prompt | Correct: "It no longer imports customer information"; other translations nearly identical; ~$0.3 for 200 reviews (estimate) |

### Where it sits in the project

```
Fetch reviews → Build category list → [Hand-label eval set] → Classify (Haiku, C1–C3) → Summaries → Dashboard
                                        ▲ this case
```

The hand labels are the ground truth every classifier experiment is scored against. An error
here does not show up as a model mistake later; it silently becomes the "right answer".

Open implication: the plan has the production classifier (Haiku) also return translations for
the dashboard. This case says to check Haiku's translations of technical phrasing before
relying on them there.

### 中文版

**背景（Situation）**
我要人工标注 200 条评论作为评估集的"标准答案"，以后所有分类实验都拿它打分。其中约四分之一不是英文，涉及 13 种语言，所以标注表需要附上英文翻译。

**任务（Task）**
翻译要准确，而且不能影响人工判断。所以我只让模型做纯翻译，不问它"这条评论有没有问题""属于哪个类别"。

**行动（Action）**
1. **先用最便宜的模型。** Haiku 翻完 200 条，大部分没问题。
2. **抽查。** 我抽看了 8 条，发现一条意大利语 "Non importa più le informazioni dei clienti" 被翻成"客户信息不再重要"，实际意思是"不再导入客户信息"。一个数据同步的功能故障，被翻成了一句情绪话。如果照这个翻译标注，这条评论可能会被标成"没有具体问题"，错误会直接写进标准答案。
3. **先试便宜的修法。** 我在提示词里加了背景说明（这是 Shopify 和 TikTok 集成 app 的评论，常涉及导入、同步），甚至直接点明 "importa" 在这种语境下通常是"导入"，还提高了思考深度。顺带修好了两个小问题（一条意大利语被认成西班牙语，"booooooo" 被标成未知语言），但那个关键错误还在。
4. **为这一步换模型。** 改用 Sonnet，同一个提示词，翻对了。其他翻译和 Haiku 几乎一样。200 条的成本约 $0.3（估算）。

**结果（Result）**
标注表用的是 Sonnet 的翻译。整个流水线的其他部分仍然默认用 Haiku，是否需要更强的模型由实验结果决定。

**收获**
选模型看的是"出错的代价"，不是一律选最便宜的。这一步是一次性的、量很小，而且它的输出会变成标准答案：错一条，以后所有实验都会被这条错误答案误导，而且没有人会发现。在这里多花 $0.3 是最划算的。反过来，每期都要跑、量大、错了能被评估发现的环节，才适合先用便宜模型，再用数据证明够不够用。

**两分钟口述版（中文）**
> "做评估集时，有四分之一评论不是英文，我先用最便宜的 Haiku 做纯翻译。抽查时发现它把意大利语的'不再导入客户信息'翻成了'客户信息不再重要'，一个功能故障变成了一句情绪话，照着标注会把错误写进标准答案。我先试了便宜的修法：加背景、直接提示这个词的意思、提高思考深度，都没用，于是这一步换成 Sonnet，翻对了，200 条才约 0.3 美元。我的原则是按出错的代价选模型：标准答案里的错误会悄悄污染之后所有实验，所以这里值得用更强的模型；而每期都跑、错误能被评估发现的环节，就先用便宜的，再用数据证明。"

### English version

**Situation**
I was preparing 200 hand-labeled reviews as the ground truth that every classifier experiment would be scored against. About a quarter were in other languages, 13 in total, so the label sheet needed English translations.

**Task**
The translations had to be accurate, and they must not steer my labels. So the model only translated: it was never asked whether a review reported a problem or which category it fit.

**Action**
1. **Cheapest model first.** Claude Haiku translated all 200, and most were fine.
2. **Spot-check.** Reading a sample of 8, I found one Italian review, "Non importa più le informazioni dei clienti", translated as "Customer information no longer matters". It actually means "It no longer imports customer information". A data-sync bug had turned into an opinion. Labeling from that translation could mark the review as having no concrete problem, and the error would go straight into the ground truth.
3. **Cheap fixes first.** I added context to the prompt (this is an app that imports and syncs store data), named "importa" explicitly, and raised the reasoning effort. That fixed two smaller issues: an Italian review detected as Spanish, and "booooooo" marked as an unknown language. The key error stayed.
4. **Switch the model for this step only.** Claude Sonnet with the same prompt got it right, and the other translations were nearly identical. The cost was about $0.30 for 200 reviews (estimated).

**Result**
The label sheet uses Sonnet's translations. The rest of the pipeline still defaults to Haiku, and whether any step needs a stronger model is decided by experiments.

**What I learned**
I choose models by the cost of their errors, not by defaulting to the cheapest. This step was one-time, small, and its output becomes the answer key: one wrong translation silently skews every later experiment, and nothing downstream would catch it. Spending $0.30 there is the best deal in the project. The steps that run every period at volume, where the evaluation will catch errors, are the ones to start cheap and upgrade only when the data says so.

**2-minute spoken version**
> "When I built the evaluation set, a quarter of the reviews weren't in English, so I had Haiku translate them, translation only, so it couldn't influence my labels. Spot-checking, I found it turned the Italian for 'it no longer imports customer information' into 'customer information no longer matters'. A sync bug became an opinion, and labeling from that would have put a wrong answer into my ground truth. Adding context, naming the word, and raising effort didn't fix it, so I switched that step to Sonnet: correct, for about thirty cents. My rule is to pick the model by the cost of its errors. A mistake in the answer key silently poisons every later experiment, so that's where a stronger model pays off. High-volume steps that the eval can check start cheap and get upgraded only if the numbers say so."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| You found this in a sample of 8. How do you know there aren't more? | I don't for certain. Haiku and Sonnet agreed on nearly everything else, and I label with the original text next to the translation, so I can check anything that reads oddly. The Review ID also links to the original. | 不能百分之百确定。但两个模型其余翻译几乎一致，标注表里原文和翻译并排，读着奇怪的可以对照原文，还能点链接看 Shopify 原评论。 |
| Why not just use Sonnet everywhere? | Cost and need. Classification runs every period; Haiku is roughly 20x cheaper, and the evaluation set will show whether it is good enough. Upgrade decisions should come from measured errors, like this one. | 分类每期都跑，Haiku 便宜约 20 倍，够不够用由评估集来证明。升级模型应该基于实测出来的错误，就像这次一样。 |
| Doesn't this affect production too? | Yes, it is an open question. The plan has the Haiku classifier return translations for the dashboard, so I will check its technical translations before relying on them. | 会，这是一个待验证的问题：计划里仪表盘的翻译由 Haiku 分类时顺便返回，上线前要专门检查它对技术用语的翻译。 |
| Why translation-only, and not let the model pre-fill labels to save time? | Pre-filled labels anchor the labeler: you end up checking the model instead of judging the review, and the evaluation then measures agreement with the model, not accuracy. | 预填标签会让人"锚定"在模型的答案上，变成核对模型而不是独立判断，评估测出来的就成了"和模型一致的程度"，而不是准确率。 |

---

## Case 3: Hand-labeling turned fuzzy boundaries into written rules

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Label blind | The owner labeled the evaluation set: dev and test shuffled together with no split column, star ratings hidden (the classifier doesn't see them either), non-English reviews shown with a translation | 200 reviews: 100 rated 1–3★, 100 rated 4–5★ |
| 2. Boundaries appear | Boundaries anticipated when designing the categories became concrete only with real reviews. Merchants describe one journey and rarely say which TikTok system failed | 3 recurring ambiguities (below) |
| 3. Verification: Seller Center or Business Center? | Both ask for business documents and both can loop or reject. First rule from the wording: "business account" seemed to point to Business Center. Later research (Shopify's setup guide, a setup video) showed TikTok Shop can be registered with a TikTok For Business account too, so the rule was corrected | Final: Business Center / Ads Manager → A1; shop signals → S1; "business account", TT4B and "connecting from Shopify" signal neither; no signal (e.g. a German HRA register number) → both S1 and A1 |
| 4. Catalog: shop or ads? | The plugin syncs products to both a shop catalog and an ads catalog | No signal → TikTok Shop default (Shop dominates the data) |
| 5. UI: plugin or Seller Center? | Product knowledge settled it: the plugin is a low-frequency sync tool; banners, deal prompts, creator collaborations and payouts live in Seller Center | Banner / ad / deal-prompt clutter → S8; other UI and "too complex" → A3; "cannot connect my account" → A1 |
| 6. What counts as a problem? | A rough check of Haiku's snippet output against the dev labels flagged 14 reviews the owner had labeled No, mostly one vague line ("too complex", "no results so far", "good, but no sale recorded") | ~93% recall, ~75% precision on has-problem (informal, not the classifier) |
| 7. Actionability rule | A problem must give a PM a to-do: a feature or product line plus what went wrong. Generic complaints are filtered out. Exception: every support complaint counts, because the support team can act on it | 44 of 100 low-star reviews had no actionable problem; 4 of 100 high-star reviews did |
| 8. Write it down, keep it honest | Rules added to the category list (now `docs/categories_v2.md`) as a dated clarification before any classifier run; existing labels re-checked against each new rule by the owner, item by item; every change logged with its reason | 8 logged label changes (2 changed to No); 1 label marked Unsure; final answer key: 60 problem reviews (dev 44, test 16) |

Not yet measured: the classifier's accuracy against this answer key (experiment C1).

### Where it sits in the project

```
Fetch reviews → Build category list → [Hand-label eval set] → Classify (Haiku, C1–C3) → Summaries → Dashboard
                                        ▲ this case
```

The labels are the answer key for every classifier experiment, and the written rules go
into the classifier prompt. If labels and prompt followed different rules, C1 would measure
the gap between the rules, not the model.

### 中文版

**背景（Situation）**
类别列表定好后，我亲自标注了 200 条评论作为评估集的标准答案。开发集和测试集打乱混在一起，不标明哪条属于哪组；星级也隐藏了，因为分类模型同样看不到星级。

**任务（Task）**
每条评论标"有没有问题"，有的话标属于哪些类别（可以多选）。设计类别时，我已经预想到了一些边界，但真正落到具体评论上，才发现很难判断。

**行动（Action）**
1. **发现商家不区分系统。** 商家把评论写在插件页面下，描述的却是从插件到 Seller Center 的整段开店经历，很少说清楚是哪个系统出了问题。由此出现了三类反复遇到的模糊情况。
2. **验证问题：是 Seller Center 还是 Business Center（BC）？** 两边都要上传营业执照、都可能卡住。我先从措辞里找线索，定了一条规则："business account" 指向 BC。后来查 Shopify 的官方设置说明、看了接入视频，发现**用 TikTok for Business 账户也能注册 TikTok Shop**，而且插件本来就是"从 Shopify 连接 TikTok"，开店和投广告都要走这一步。于是我修正了规则：
   - 只有提到 Business Center、Ads Manager 的 → 归账号连接（A1）。
   - 有开店线索的 → 归开店审核（S1）。
   - "business account"、TT4B、"从 Shopify 连接"都不算任何一边的线索；完全没有线索的（比如只说德国 HRA 商业登记号的问题）→ 两边都标，让两个团队都能看到。
   - 当初定下那条规则的评论，也按修正后的规则改了标签，并记录了原因。
3. **商品目录：是 Shop 的还是广告的？** 插件会把商品同时同步到两边。看不出来时默认归 Shop，因为数据里绝大多数是 Shop。
4. **界面问题：是插件还是 Seller Center？** 这一点靠产品知识解决：插件是低频使用的同步工具，横幅、促销提示、达人合作、回款这些高频功能都在 Seller Center。所以：
   - 抱怨横幅、广告、催着打折的 → 归 Seller Center 的类别。
   - 其他界面问题和"太复杂" → 归插件的界面类别。
   - 明确说"连不上账号"的 → 归账号连接。
5. **"什么才算问题"。** 我拿 Haiku 建类别时拆出的片段，和我的开发集标注粗略对比了一下：召回率约 93%，但它多报了 14 条我标"没问题"的。看下来，这些大多是一句笼统的话，比如"太复杂了"、"还没效果"、"挺好的，就是还没卖出去"。我定了一条规则：**一条评论算"有问题"，必须能给 PM 一个可以做的事**，也就是指出了哪个功能或产品线、出了什么问题。笼统的抱怨直接筛掉。唯一的例外是客服投诉，哪怕只有一句"没有客服"也保留，因为客服部门可以据此行动。
6. **写下来，保持诚实。** 在跑任何分类实验之前，把所有规则写进类别列表，作为一份带日期的补充说明。每定一条新规则，就回头逐条检查已有的标签。每次改标签都记录原标签、新标签和原因，只按规则改，不因为"AI 说得也有道理"而改。

**结果（Result）**
- **规则：** 4 类边界情况都有了明文规则，标注和以后的分类提示词用同一套。
- **标签：** 共记录 8 次修改（其中 2 条改成"没问题"），只有 1 条标了"不确定"。
- **最终答案：** 60 条问题评论，开发集 44 条，测试集 16 条。
- **一个发现：** 1–3★ 的低星评论里，有 44% 其实没有任何 PM 能行动的具体问题；而 4–5★ 的好评里，有 4% 藏着具体问题。

**收获**
类别设计在纸上看起来很清楚，只有落到真实数据上，边界才会暴露出来。标注不只是给模型准备答案，它本身就是在打磨产品定义。我判断"算不算问题"，最后回到这个工具的用户：PM 看了能不能行动。

**两分钟口述版（中文）**
> "定好类别后，我盲标了 200 条评论作为标准答案：打乱顺序、隐藏星级。真正标的时候才发现，商家描述的是一整段开店经历，很少说是哪个系统出的问题。比如验证失败，可能是 Seller Center，也可能是 Business Center。我从措辞里找线索，'business account' 基本就是 BC；完全没线索的就两边都标。界面问题靠产品知识判断：横幅、促销都在 Seller Center，插件本身很少用。我还拿模型的输出和我的标注粗略对比，发现分歧大多是'太复杂了'这种笼统抱怨，于是定了一条规则：只有能给 PM 一个待办事项的才算问题，客服投诉例外，因为客服团队能处理。所有规则都在跑分类实验之前写下来，每次改标签都记录原因。结果，最终 60 条问题评论；低星评论里有 44% 其实没有可行动的问题。"

### English version

**Situation**
Once the categories were frozen, I hand-labeled 200 reviews as the answer key for the classifier. Dev and test were shuffled together with no split column, and star ratings were hidden, because the classifier doesn't see them either.

**Task**
For each review: does it report a problem, and which categories does it belong to (multi-label)? I had anticipated some boundaries when designing the categories, but they only became concrete once I was looking at real reviews.

**Action**
1. **Merchants don't name the system.** They write on the plugin's page but describe their whole journey through the plugin and TikTok Shop Seller Center, rarely saying which system failed. Three ambiguities kept coming back.
2. **Verification: Seller Center or Business Center?** Both ask for business documents, and both can loop or reject. My first rule came from the wording: "business account" seemed to point to Business Center. Then I checked Shopify's setup guide and watched the onboarding flow: a TikTok Shop can be registered with a TikTok For Business account too, and every merchant "connects from Shopify", whether for ads or shop. So I corrected the rule:
   - Only Business Center or Ads Manager mentions → account connection (A1).
   - Shop signals → shop verification (S1).
   - "business account", TT4B and "connecting from Shopify" signal neither; with no signal at all, like a complaint about a German commercial-register number → both, so both teams see it.
   - The review that had prompted the first rule was relabeled under the corrected one, with the reason logged.
3. **Catalog: shop or ads?** The plugin syncs products to both. With no signal, it defaults to Shop, which dominates the data.
4. **UI: plugin or Seller Center?** Product knowledge settled this one. The plugin is a low-frequency sync tool; banners, deal prompts, creator collaborations and payouts live in Seller Center. So:
   - Banner, ad and deal-prompt clutter → a Seller Center category.
   - Other UI and "too complex" complaints → the plugin's interface category.
   - "I can't connect my account" → account connection.
5. **What counts as a problem?** A rough comparison of an LLM's earlier output against my dev labels showed about 93% recall but 14 extra flags, mostly one vague line: "too complex", "no results yet", "good, but no sale recorded". I set a rule: **a review reports a problem only if it gives a PM a to-do**, a feature or product line plus what went wrong. Generic complaints are filtered out. The one exception is support complaints, even a one-liner like "no customer support", because the support team can act on them.
6. **Write it down, keep it honest.** All rules went into the category list as a dated clarification before any classifier run. After each new rule, I re-checked existing labels item by item. Every change was logged with the old label, the new label and the reason, and labels changed only when they broke a written rule, never because a model's answer sounded convincing.

**Result**
- **Rules:** four boundary types now have written rules, shared by the labels and the future classifier prompt.
- **Labels:** 8 logged changes (2 turned to "no problem"), and only 1 label marked unsure.
- **Final answer key:** 60 problem reviews, 44 in dev and 16 in test.
- **A finding:** 44% of 1–3★ reviews contained no actionable problem, and 4% of 4–5★ reviews did.

**What I learned**
A taxonomy looks clean on paper. Its boundaries only show up in real data. Labeling isn't just preparing answers for a model; it's how the product definition gets sharpened. When I had to decide what even counts as a problem, I went back to the user of the tool: can a PM act on it?

**2-minute spoken version**
> "After freezing the categories, I blind-labeled 200 reviews as the answer key: shuffled, star ratings hidden. Real data exposed boundaries I'd only half-anticipated. Merchants describe one journey and rarely say which system failed. A verification failure could be Seller Center or Business Center, so I looked for signals in the wording: 'business account' almost always means Business Center, and with no signal at all I tag both, so both teams see it. For UI complaints I used product knowledge: banners and deal prompts live in Seller Center, not the plugin. A rough comparison with an LLM's output showed most disagreements were vague one-liners like 'too complex', so I set a rule: it's a problem only if it gives a PM a to-do, except support complaints, which the support team can act on. Every rule was written down before any classifier run, and every label change was logged with a reason. The final answer key has 60 problem reviews, and 44% of low-star reviews turned out to have nothing actionable."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| You changed labels after seeing model output. Isn't that biased? | Only on dev, only when a label broke a rule written down first, and every change is logged with its reason. "The model sounds right" was never a reason. The test set's labels were checked only against the same written rules, and they are reported as logged changes. | 只在规则写下之后、标签违反规则时才改，每次改动都有记录；"模型说得有道理"从来不是改的理由。测试集只按同样的明文规则检查，改动全部记录在案。 |
| Why filter out generic complaints? Isn't negative sentiment useful? | The dashboard is for PMs to find issues to fix. "Too complex" gives no feature and no failure, so it adds noise to category counts. Overall sentiment is still visible in ratings and the negative-review charts. | 仪表盘是给 PM 找要修的问题用的。"太复杂"没说哪个功能、出了什么错，只会给类别数字添噪音。整体情绪仍然能从评分和差评图表里看到。 |
| Why tag both categories when unclear, instead of picking one? | Recall comes first: a missed issue never reaches its owner, while an extra review in a list costs seconds to dismiss. Counts already overlap because reviews are multi-label, so totals count unique reviews. | 召回优先：漏掉的问题永远到不了负责人手里，多一条评论只需几秒就能划掉。本来就允许多标签，总数按去重后的评论计算。 |
| With only 16 problem reviews in the test set, how reliable is the final score? | Not very precise: roughly ±20 points on recall. I'll report the range, not a single number, and treat per-category scores for small categories as indicative only. | 不够精确，召回率大约有 ±20 个百分点的误差。报告时给出范围而不是单个数字，小类别的分数只作参考。 |

---

## Case 4: Measure before you trust a score: confounding, noise and self-consistency

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Baseline | C1: Haiku with a prompt generated from the category list, 120 dev reviews | Problem recall 93%, precision 89%; category labels 75% / 65% (original answer key) |
| 2. A big round of changes | The owner's prompt review changed the category list (19 → 16 categories, 4 → 3 areas), several rules, some labels and the prompt wording, then C2a ran | On the same (rescored) answer key, C2a was flat against C1 |
| 3. Recognize the confound | Categories, labels and prompt had all moved at once, so no change could be credited | — |
| 4. Reset | Froze categories and answer key; rescored old runs on the same key (retired categories mapped to their new ones); C2a became the clean baseline; one change per round from then on | — |
| 5. Measure noise | Re-ran the identical C2a prompt twice | Same prompt: problem recall 90–94%, precision 90–96%, category scores ±2–3 points; A3 predictions 7–10 |
| 6. Re-read the errors | 3 of the 5 false alarms analyzed in C2a flipped between identical runs | A single run had overstated those patterns |
| 7. One controlled change | C2b: aligned three conflicting rules | Precision 98% (just above the band), A3 over-use down, one error fixed in every run; the rest within noise |
| 8. Know the answer key's bias | Dev labels had moved toward the model during error review, so dev scores flatter it; the test set was re-labeled blind | Self-consistency vs first labels: has-problem 98% (Cohen's kappa 0.93), category overlap 64% |
| 9. Stop when gains stop | 3 reviews were missed in every run; widening the rule risked new errors elsewhere | Misses accepted; C2c not run |

Not yet measured: the final score on the blind test set.

### Where it sits in the project

```
Fetch → Categories → Hand labels → [Classifier experiments C1 → C2b] → (test set, once) → Summaries → Dashboard
                                     ▲ this case
```

The classifier's numbers decide whether the dashboard can be trusted. This case is about
making those numbers mean something before acting on them.

### 中文版

**背景（Situation）**
我用 Haiku 给商家评论分类：先判断有没有问题，再分进 16 个类别之一。我用一份人工标注的开发集（120 条）来测每一版提示词。

**任务（Task）**
找出哪些提示词修改真正提高了准确率。

**行动（Action）**
1. **基线：** C1 的问题召回率 93%、精确率 89%。
2. **一大轮修改之后，结果持平：** 审阅提示词时，我同时改了类别列表（19 类改成 16 类）、好几条规则、一部分标签和提示词措辞，然后跑了 C2a。按同一份标准答案重新打分后，和 C1 基本持平。
3. **意识到实验被混淆了：** 类别、标签、提示词三样同时在变，任何变化都没法归因到某一处修改。于是我停下来重设实验：冻结类别和标准答案，把旧的运行结果按同一份答案重新打分，已删除的类别映射到它们的新归属；以 C2a 为新的基线；之后每一轮只改一处。
4. **测随机波动：** 把同一个提示词原样再跑两次。什么都不改，召回率在 90%–94% 之间、精确率在 90%–96% 之间跳动；某个类别的预测次数在 7 到 10 次之间变化。
5. **回头看错误：** 我之前分析的 C2a 的 5 条"多报"里，有 3 条在同一个提示词下也时对时错。只跑一次就分析错误，会把运气当成规律。
6. **做一次受控的修改：** C2b 只修正了三条互相矛盾的规则。精确率 98%，刚好高出波动范围；被滥用的类别减少了；有一条在三次运行中都判错的评论被修好了。其余变化都在波动范围内，我如实报告"没有可测量的变化"。
7. **认清标准答案本身的偏差：** 看错误时，我把开发集的一部分标签改向了模型的答案，每条都对应一条之前漏用的规则。这会让开发集的分数偏向模型。所以我在一张空白表上**盲标了测试集**。和第一次的标签对比，"有没有问题"的一致率是 98%（kappa 0.93），类别重合只有 64%。这说明第一层的分数可信，而类别本身就有一定模糊，可以作为设定目标值的参考。
8. **该停就停：** 有 3 条评论每次都被漏掉。补充规则可以修好它们，但规则会变复杂、可能带来新的错误。我选择接受这 3 条已知的漏报，不再继续调。

**结果（Result）**
- **第一层：** 问题召回率稳定在 92%。
- **类别：** 召回率 / 精确率从 76% / 84% 提高到 84% / 91%，同时如实标注了这个提升里有多少是可信的。
- **测试集：** 按最终规则独立标注好，留到最后只跑一次。

**收获**
一个分数在知道它的波动范围之前，没有意义。一次只改一处、先测波动、警惕标准答案向模型靠拢，这些比多调几轮提示词更重要。

**两分钟口述版（中文）**
> "我在调分类提示词的时候，第一轮同时改了类别、规则、标签和提示词，结果分数持平，我意识到这个实验什么也说明不了。于是我冻结了类别和标准答案，把旧结果按同一份答案重新打分，之后每轮只改一处。我还把同一个提示词原样重跑了两次，发现什么都不改，分数也会跳两三个百分点，而我之前分析的 5 条错误里有 3 条其实是随机的。之后那一轮受控修改，我只把超出波动范围的变化算作提升。我还发现自己看错误时把一部分开发集标签改向了模型，所以盲标了测试集来做最终评估，前后两次'有没有问题'的一致性是 kappa 0.93，类别重合 64%，这也成了我设定目标的参考。"

### English version

**Situation**
I built a Haiku classifier that decides whether a merchant review reports a problem and which of 16 categories it belongs to, and I scored each prompt version against a 120-review hand-labeled dev set.

**Task**
Find out which prompt changes actually improved accuracy.

**Action**
1. **Baseline:** C1 reached 93% recall and 89% precision on problem detection.
2. **A flat result after a big round:** in one review round I changed the category list (19 to 16 categories), several rules, some labels and the prompt wording, then ran C2a. Rescored on the same answer key, it was flat against C1.
3. **Recognizing the confound:** categories, labels and prompt had all moved at once, so nothing could be credited to any one change. I reset the experiment: froze the categories and the answer key, rescored the old runs on that same key (mapping retired categories to their new homes), made C2a the clean baseline, and allowed one change per round from then on.
4. **Measuring noise:** I re-ran the identical prompt twice. With nothing changed, recall moved between 90% and 94% and precision between 90% and 96%, and one category's predictions ranged from 7 to 10.
5. **Re-reading the errors:** three of the five false alarms I had analyzed in C2a flipped between identical runs. A single run had made luck look like a pattern.
6. **One controlled change:** C2b only fixed three contradictory rules. Precision reached 98%, just above the noise band; over-use of one category dropped; one error that had appeared in every run was fixed. Everything else stayed within noise, and I reported it as "no measurable change".
7. **Knowing the answer key's bias:** while reviewing errors, I had moved some dev labels toward the model's answers, each tied to a rule the first label had missed. That flatters the model on dev. So I re-labeled the test set blind from a blank sheet. Against my first labels, problem detection agreed 98% (Cohen's kappa 0.93), but category overlap was only 64%. Layer-1 scores are trustworthy; categories have real ambiguity, which sets a realistic ceiling for targets.
8. **Stopping when gains stop:** three reviews were missed in every run. A broader rule could catch them but would make the prompt more complex and risk new errors, so I accepted them as known misses.

**Result**
- **Layer 1:** problem recall held at 92%.
- **Categories:** recall and precision rose from 76% / 84% to 84% / 91%, with an honest note on how much of that gain is real.
- **Test set:** re-labeled blind under the final rules, kept for one final run.

**What I learned**
A score means nothing until you know how much it moves on its own. One change at a time, measuring noise, and watching for labels drifting toward the model mattered more than more rounds of prompt tweaking.

**2-minute spoken version**
> "My first prompt-review round changed the categories, rules, labels and prompt all at once, and the score came out flat, so I realized the experiment couldn't tell me anything. I froze the categories and the answer key, rescored old runs on that same key, and allowed one change per round. Then I re-ran the identical prompt twice: with nothing changed, scores moved two to three points, and three of the five errors I had analyzed turned out to be random. From then on I only counted changes outside that noise band as gains. I also noticed I'd moved some dev labels toward the model during error review, so I re-labeled the test set blind for the final evaluation. My own agreement was kappa 0.93 on problem detection but only 64% on categories, which became my reference for realistic targets."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why not just run more prompt iterations? | Without knowing the noise band, I couldn't tell a better prompt from a lucky run. Two extra runs cost about $0.10 and changed how I read every result after. | 不知道波动范围，就分不清是提示词更好还是运气好。多跑两次只花约 0.1 美元，却改变了之后对每个结果的解读。 |
| Isn't changing labels after seeing model output cheating? | It can be. I only changed labels that broke a written rule, logged every change with its reason, said openly that dev scores now flatter the model, and kept a blind test set for the real score. | 有可能变成作弊。所以只改违反明文规则的标签，每次都记录原因，公开说明开发集分数因此偏高，并留了盲标的测试集来报真实分数。 |
| What does 64% self-agreement on categories mean for the model? | Categories have real ambiguity; part of the 64% also comes from rules changing between my two labelings. I won't set a category target near 100%; the model's category scores should be judged against human consistency. | 类别本身有模糊，64% 里也有一部分来自两次标注之间规则的变化。所以不会把类别目标定在接近 100%，模型的类别分数要和人的一致性相比。 |
| Why accept known misses? | Each extra rule makes the prompt longer and can shift other decisions. Three stable misses with a clear cause were cheaper to accept and report than to fix with a rule that might break more. | 每加一条规则，提示词就更长，还可能影响其他判断。3 条原因清楚的稳定漏报，接受并如实报告，比用一条可能带来更多问题的规则去修更划算。 |

---

## Case 5: When the model is inconsistent, check your rules first

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. A puzzling pattern | The model seemed both too strict (3 real problems missed) and too lenient (5 general complaints flagged) | C2a dev errors |
| 2. Found the cause in the prompt | Rule 1 said general "too complex" complaints are filtered out; rule 11 and the A3 definition said to tag them A3. Both were written the same day; the labels had been updated to the later rule, the prompt kept both | 4 of the 5 false alarms matched rule 11 word for word |
| 3. Aligned the rules | "Too complex" counts only alongside a specific problem; "no results yet" is not an ad complaint | C2b fixed the most stable of these errors |
| 4. Numbered the rules | So changes could be discussed precisely; a printable draft prompt after every change | 13 numbered rules (later 12) |
| 5. Second conflict | Reading the numbered rules, the owner spotted that "denials → Shop" contradicted "verification with no signal → both" | Rule removed; one principle: when the system is unclear, tag both |
| 6. Definition examples matter | A category definition used two reviews the owner had labeled "no problem" as examples; the model followed the definition | Owner aligned labels with the examples |
| 7. Principles are not rules | "Classify by the merchant's goal" told the model nothing it could act on | Removed from the rules, kept as design rationale |
| 8. Prune empty categories | Criteria: is there data, would anyone act on it, does it confuse the model. App support (A4) failed all three | 19 → 18 → 16 categories, 4 → 3 areas |
| 9. Restraint | Declined a general "tag both sides" rule for cases with no real examples; declined to widen rule 1 for 3 misses | Rules only for real cases |

### Where it sits in the project

```
Categories → Hand labels → [Classifier prompt review, C2a → C2b] → Test set → Summaries → Dashboard
                            ▲ this case
```

The prompt is generated from the category list, so the same rules drive both the labels
and the classifier. Keeping those rules consistent is what makes the evaluation fair.

### 中文版

**背景（Situation）**
我的分类提示词由一份类别列表自动生成，里面有 16 个类别和十几条归类规则。这些规则是在几天的标注过程中，一条条根据真实评论加进去的。

**任务（Task）**
从错误中找出提示词该怎么改。

**行动（Action）**
1. **一个让人困惑的现象：** 模型看起来既太严（漏掉了 3 条真实问题），又太松（把 5 条笼统的抱怨标成了问题）。
2. **在提示词里找到原因：** 规则 1 说"太复杂"这类笼统抱怨要筛掉，规则 11 和一个类别的定义却说要给它们打标签。两条规则是同一天先后写的；标签按后来的规则改了，提示词里新旧规则却同时存在。5 条多报里有 4 条，几乎就是规则 11 的原话。
3. **对齐规则：** "太复杂"只有伴随一个具体问题时才打标签；"还没效果"不算广告抱怨。之后的 C2b，修好了其中最稳定的那条错误。
4. **给规则编号：** 方便准确讨论改哪一条；每次修改后都重新打印一份草稿提示词。
5. **第二处冲突：** 规则编号后，我在通读时发现"被拒默认归 Shop"和"看不出是哪边的验证问题两边都标"互相矛盾。删掉前一条，统一成一个原则：看不出是哪个系统，就两边都标。
6. **定义里的例子会教模型：** 一个类别的定义里用了两条我标为"没问题"的评论当例子，模型照着定义判断。我保留了例子，把标签改成和例子一致。
7. **原则不等于规则：** "按商家目标分类"这句话对人有道理，模型却没法据此做出判断。我把它从规则里删掉，作为设计理由保留在文档里。
8. **删掉空类别：** 判断标准有三个：有没有数据、有没有人会因此行动、会不会干扰模型。插件客服这个类别三项都不占，于是合并。类别从 19 个减到 16 个，大类从 4 个减到 3 个。
9. **克制：** 拒绝为还没出现过的情况写通用规则；也拒绝为 3 条漏报把规则 1 写得更复杂。

**结果（Result）**
- **规则：** 从 13 条减到 12 条，不再互相矛盾；类别从 19 个减到 16 个。
- **效果：** 唯一一次受控的修改（对齐规则），修好了最稳定的那类错误。
- **方法：** 每次改规则，都回头检查有没有冲突，并把受影响的标签对齐。

**收获**
模型表现得前后不一致时，第一反应不该是"模型太严"或"太松"，而是去提示词里找互相矛盾的地方。规则是一点点加出来的，加新规则时必须回头读旧规则。好的提示词靠删减和一致性，而不是不停地往上加。

**两分钟口述版（中文）**
> "调分类器时，模型看起来既漏报又多报，像是前后矛盾。我回到提示词里找，发现两条规则在打架：一条说笼统的'太复杂'要筛掉，另一条说要打界面标签。它们是同一天先后写的，我更新了标签，却没删旧规则。对齐之后，最稳定的那类错误就修好了。之后我给规则编了号，通读时又发现一处冲突，于是统一成'看不出是哪个系统就两边都标'。我还删掉了一条对模型没有指导意义的原则，合并了没有数据、也没人会据此行动的类别，并且没有为还没出现的情况去写规则。我的结论是：提示词要靠一致和删减，而不是一直往上加。"

### English version

**Situation**
My classifier prompt is generated from a category list with 16 categories and about a dozen placement rules, added one by one over several days of labeling real reviews.

**Task**
Work out from the errors how the prompt should change.

**Action**
1. **A puzzling pattern:** the model looked both too strict (it missed 3 real problems) and too lenient (it flagged 5 general complaints).
2. **The cause was in the prompt:** rule 1 said general "too complex" complaints are filtered out, while rule 11 and a category definition said to tag them. Both rules were written the same day; I had updated the labels to the later one, but the prompt still held both. Four of the five false alarms matched rule 11 almost word for word.
3. **Aligning the rules:** "too complex" now counts only alongside a specific problem, and "no results yet" is not an ad complaint. The next run, C2b, fixed the most stable of those errors.
4. **Numbering the rules:** so changes could be discussed precisely, with a printable draft prompt after every change.
5. **A second conflict:** reading the numbered rules end to end, I spotted that "denials default to Shop" contradicted "verification with no signal goes to both". I removed the first and kept one principle: when the system is unclear, tag both.
6. **Definition examples teach:** a category definition used two reviews I had labeled "no problem" as its examples, and the model followed the definition. I kept the examples and aligned the labels.
7. **Principles aren't rules:** "classify by the merchant's goal" made sense to a person but gave the model nothing to act on. I removed it from the rules and kept it as design rationale.
8. **Pruning empty categories:** three tests: is there data, would anyone act on it, does it confuse the model. The app-support category failed all three and was merged. Categories went from 19 to 16 and areas from 4 to 3.
9. **Restraint:** I declined a general rule for cases with no real examples yet, and declined to complicate rule 1 to catch three misses.

**Result**
- **Rules:** 12 rules instead of 13, with no conflicts; 16 categories instead of 19.
- **Effect:** the one controlled change, aligning the rules, fixed the most stable class of error.
- **Method:** every rule change now comes with a conflict check and with aligning the affected labels.

**What I learned**
When a model seems inconsistent, look for contradictions in the prompt before calling it too strict or too lenient. Rules accumulate, so every new rule means re-reading the old ones. Good prompts come from consistency and pruning, not from piling on more instructions.

**2-minute spoken version**
> "While tuning the classifier, the model seemed to miss real problems and flag vague ones at the same time. I went back to the prompt and found two rules fighting: one said to filter general 'too complex' complaints, another said to tag them as UI issues. They were written the same day; I'd updated my labels but never removed the old rule. Aligning them fixed the most stable error. I then numbered the rules, spotted a second conflict while reading them end to end, and replaced both with one principle: when the system is unclear, tag both sides. I also cut a rule that was a principle rather than an instruction, merged categories that had no data and no owner to act on them, and refused to write rules for cases that hadn't appeared yet. My takeaway: prompts get better through consistency and pruning, not by adding more."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| How do you catch rule conflicts before they cost you? | Number the rules, re-read all of them after every change, and ask for each rule: could any other rule send the same review somewhere else? The prompt is also generated from one source, so labels and prompt can't drift. | 给规则编号，每次修改后通读全部规则，问自己：同一条评论会不会被别的规则指向别处？提示词由同一份文件生成，标签和提示词不会各说各话。 |
| Why merge categories instead of adding more? | An empty category adds prompt length and a wrong option for the model, and nobody acts on it. Fewer, clearer categories helped the model and the dashboard's readers. | 空类别只会增加提示词长度、多一个选错的机会，而且没人会据此行动。少而清楚的类别对模型和看仪表盘的人都更好。 |
| Why not write rules for every edge case? | Rules for imagined cases can't be tested and make the prompt harder to follow. I add a rule when real data shows the case. | 为想象的情况写规则，既测不出效果，又让提示词更难遵循。等真实数据出现了再加。 |
| Wasn't "tag both when unclear" double counting? | Reviews already carry up to three categories, so counts overlap anyway; totals count unique reviews. Recall comes first: a missed issue never reaches its owner. | 本来就允许多标签，数字本来就会重叠，总数按去重后的评论计算。召回优先：漏掉的问题永远到不了负责人手里。 |

---

## Case 6: A stronger model as labeler, and scoring only what the text can tell

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Test set too small | The final classifier's recall on the first test set could not be told apart from the 90% target | 89% recall, 95% CI 67–97%, only 18 problem reviews |
| 2. Bigger pool, labeling cost | Fetched older low-star reviews; every review never used for categories or tuning went into test set v2 | 201 reviews (138 rated 1–3★); ~90 problem reviews expected |
| 3. Changed the labeling rule, with conditions | Owner allowed a stronger model to draft labels only if it passed calibration against the owner's labels and the owner then reviewed; the classifier never drafts its own key | Rule written into the project instructions |
| 4. Calibrated Opus against the owner | Same prompt as the classifier, on the 200 reviews the owner had hand-labeled; bar set against the owner's own consistency between two labelings | Has-problem kappa 0.98 / 0.97 (owner vs self 0.93): pass. Category match rate 87% / 89% (bar 90%): just below, no better than Haiku. Cost $3.19 |
| 5. Found correlated errors | Opus's only 2 has-problem disagreements with the owner were the same calls Haiku made | Opus and Haiku agree on 195 of 200 |
| 6. Designed the review around that | Since checking only model disagreements would miss shared errors, the owner reviews where shared errors hide: every low-star review Opus called no-problem, a random sample of high-star ones, and all categories | 159 of 201 reviewed (70 has-problem checks, 89 category checks); 42 keep Opus's label, marked as not reviewed. Draft cost $3.37 |
| 7. Reviewing exposed two unfair scoring rules | "Unclear system → tag both" (verification S1 + A1, catalog S4 + M1) is a routing rule, but scoring required both; A3 (interface / complexity) can be read into many complaints that never state it | Owner: either category of a pair counts; A3 not scored. Labels and classifier unchanged |
| 8. Rescored every run, both directions | Applied to all past runs; documented before and after | C2d dev category match 91% → 96% → 93%; test 88% → 94%; category precision up in every run; best classifier unchanged |
| 9. Owner's review | Reviewed pre-filled drafts | 9 of 159 labels changed (6%); none of the 70 Opus no-problem reviews flipped to Yes; 88 problem reviews in the key |
| 10. Result on test set v2 | C2d run once ($0.085) | Recall 93% (82/88, CI 86–97%), precision 99%, category match 90% (73/81): all targets met on the point estimate. Caveats: mostly older reviews; key's has-problem labels nearly all Opus's |
| 11. One more scoring change, after the run | Support counted once: shop, marketing and unclear-area support (S7, M3, G1) all reach the support team | Category match 90.1% → 91.4%; owner adopted 91.4% as the official figure and reports the pre-run 90.1% beside it |
| 12. Back to the review's real purpose | The owner pointed out the review was meant to test whether Opus can replace the owner as judge, a step the run had skipped. Compared Opus drafts with the reviewed labels | Has-problem kappa 0.99 (158/159), category match 95% (83/87); not blind (anchored), read next to the blind calibration (87% / 94%) |
| 13. Decision: Opus labels alone from now on | Owner chose full replacement over "Opus for has-problem, owner for categories" and over a blind anchoring check first | Conditions: only with the calibrated prompt and category list; risks recorded (category agreement, correlated errors); every Opus-only result says so |

### Where it sits in the project

```
Categories → Labels → Classifier experiments → [Test set v2: labeler calibration, review, scoring rules] → Summaries → Dashboard
                                                ▲ this case
```

The test set is the only honest measure of the classifier. This case is about making it
large enough to trust without the owner labeling 200 reviews from scratch, and about making
sure the score measures what a model can actually read from a review.

### 中文版

**背景（Situation）**
我的评论分类器在第一个测试集上的问题召回率是 89%，目标是 90%。但测试集里只有 18 条问题评论，95% 置信区间是 67%–97%，根本分不出 89% 和 90%。我需要一个大得多的测试集，而手工标注 200 条要花很多时间。

**任务（Task）**
在不降低标准答案可信度的前提下，用更强的模型帮忙标注，并确保评分公平。

**行动（Action）**
1. **先改规则，再用模型：** 我允许更强的模型起草标签，但有两个条件：先在我手工标过的数据上通过校准，再由我审核。被评估的分类器永远不能给自己出答案。
2. **校准 Opus：** 用和分类器相同的提示词，在我标过的 200 条评论上跑 Opus。及格线参照我自己两次标注之间的一致性来定。判断"有没有问题"的 kappa 达到 0.98 和 0.97，高于我自己的 0.93，通过；类别匹配率 87% 和 89%，略低于 90% 的及格线，也不比 Haiku 好。
3. **发现错误是相关的：** Opus 和我不一致的只有 2 条，而这 2 条 Haiku 也判错了，判法一模一样。两个模型在 200 条里有 195 条判断一致。所以只检查"两个模型意见不同"的评论，会漏掉它们共同的错误。
4. **按这个发现设计审核：** 我审核共同错误最可能藏的地方：所有被 Opus 判为"没问题"的 1–3★ 评论、随机抽取的一部分 4–5★ 评论，以及所有评论的类别。201 条里我审 159 条，剩下 42 条沿用 Opus 的标签，并标记为"未审核"。
5. **审核时发现评分不公平：** 有两类情况，评分要求的是从评论里读不出来的东西。
   - "看不出是哪个系统就两边都标"本来是为了让两边团队都看到，属于路由规则，评分却要求模型两边都标对。
   - 界面复杂度（A3）可以从很多抱怨里"解读"出来，但用户并没有直接说。
   我决定：两边都标的情况，标对一个就算对；A3 不计分。标注规则和分类器都不变。
6. **所有实验按新口径重算，并记录前后对比：** 分数有升有降。dev 的类别匹配率 91% → 96% → 93%，测试集 88% → 94%；每一轮的类别精确率都上升了；最佳分类器仍然是同一个。
7. **回到审核的本来目的：** 跑完分类器后我发现，审核真正要回答的问题是"Opus 能不能代替我当评判"，而这一步被跳过了。补做对比：在我审过的 159 条里，"有没有问题"的 kappa 是 0.99，类别匹配率 95%。但这次我是在预填答案上修改的，不是盲测，数字会被锚定效应拉高，所以要和之前的盲测（类别 87% / 94%）放在一起看。
8. **决定：以后由 Opus 独立标注。** 两层证据都显示"有没有问题"Opus 比我自己还稳定；类别层盲测略低于及格线，这个风险我接受，并写明条件：只在校准过的提示词和类别表下有效，类别表一变就重新校准；用 Opus 标签算出的结果都要注明。

**结果（Result）**
- **省下的时间：** 审核 159 条、大部分是预填好的，比从零标 201 条省时间；我改了其中 9 条（6%）。具体省了多少时间**没有测量**。
- **花费：** 模型费用 $3.19（校准）+ $3.37（起草）。
- **口径：** 评分规则在新测试集出结果之前就定好了。
- **事后又加的一条规则：** 客服算一组（S7、M3、G1）。类别匹配率从 90.1% 变成 91.4%。我采用 91.4% 作为正式成绩，因为客服只要被送到客服团队就达到了目的；同时把考前规则下的 90.1% 写在旁边。
- **标注员：** 以后的测试集由 Opus 独立标注，我不再审核。
- **新测试集上的结果：** 召回率 93%（82/88，95% 置信区间 86%–97%），精确率 99%，类别匹配率 90%，三个目标按点估计都达到了。置信区间的宽度从 30 个百分点缩小到 11 个。需要注意两点：大部分评论是 12 个月以前的；标准答案里"有没有问题"几乎都是 Opus 的判断，两个模型共同的错误在这里显示不出来。

**收获**
用 LLM 当标注员，"它和人一致"不够，还要看它的错误和被评估的模型是否相关。相关的话，审核就要放在共同错误会藏的地方。评分口径本身也是产品决定：它应该衡量模型从文本里能读出来的东西，而不是我们的路由惯例。改口径时要对所有实验统一重算，升和降都要记录。另外，审核预填答案得到的一致性不是盲测，只能作为参考；要决定"能不能代替人"，要靠盲测。还有，一个步骤有两个目的时，别因为拿到了一个产出就忘了另一个。

**两分钟口述版（中文）**
> "我的分类器在测试集上召回率 89%，但测试集只有 18 条问题评论，置信区间从 67% 到 97%，没法判断有没有达到 90% 的目标。要建一个更大的测试集，我考虑用更强的模型帮忙标注，但先定了规矩：必须在我标过的数据上通过校准，而且我要审核。校准结果是，Opus 判断'有没有问题'比我自己前后两次标注还一致，但类别并不比被测的 Haiku 好。更关键的是，Opus 判错的两条，Haiku 也错在同一处，说明它们的错误是相关的。所以我没有只看'两个模型意见不同'的评论，而是去审共同错误最可能藏的地方：所有被判为没问题的差评。审核过程中我还发现评分本身不公平：有些类别要求模型读出评论里根本没写的东西。我改了口径，对所有实验统一重算，分数有升有降，结论不变。最后在 88 条问题评论的新测试集上，召回率 93%，置信区间 86% 到 97%，三个目标都达到了。不过我也会说明：这里的标准答案主要来自 Opus，它和 Haiku 共同的错误显示不出来。最后我又回到审核的本来目的，对比了 Opus 和我的标注，结合盲测结果，决定以后的测试集由 Opus 独立标注，同时写明了它在类别层的风险和适用条件。"

### English version

**Situation**
My review classifier scored 89% problem recall on the first test set against a 90% target, but that set had only 18 problem reviews: the 95% confidence interval ran from 67% to 97%, so 89% and 90% were indistinguishable. I needed a much larger test set, and hand-labeling 200 reviews takes a lot of time.

**Task**
Use a stronger model to help label without weakening trust in the answer key, and make sure the scoring is fair.

**Action**
1. **Rule first, model second:** I allowed a stronger model to draft labels only if it first passed calibration against my own hand labels and I then reviewed its drafts. The classifier being evaluated never drafts its own answer key.
2. **Calibrating Opus:** I ran Opus with the classifier's exact prompt on the 200 reviews I had hand-labeled, with the bar set against my own consistency between two labelings. On "does this review report a problem" it reached kappa 0.98 and 0.97, above my own 0.93: pass. On categories it reached 87% and 89% match, just under the 90% bar and no better than Haiku.
3. **Correlated errors:** Opus disagreed with me on only 2 reviews, and Haiku made exactly the same calls on both. The two models agreed on 195 of 200. Checking only the reviews where the models disagree would miss their shared mistakes.
4. **Review designed around that:** I review where shared errors hide: every low-star review Opus called no-problem, a random sample of high-star ones, and every category. That's 159 of 201 reviews; the other 42 keep Opus's label and are marked as not reviewed.
5. **Reviewing exposed unfair scoring:** in two places the score asked for something the review text can't tell.
   - "Tag both when the system is unclear" is a routing rule, so both teams see the review, but scoring required the model to get both.
   - Interface complexity (A3) can be read into many complaints that never state it.
   I made either category of a pair count as correct and stopped scoring A3. The labeling rules and the classifier stayed the same.
6. **Rescored every run, before and after on record:** scores moved both ways. Dev category match went 91% → 96% → 93%, and test went 88% → 94%. Category precision rose in every run, and the best classifier stayed the same.
7. **Back to the review's purpose:** after running the classifier I realized the review's real question, whether Opus can replace me as judge, had been skipped. Comparing Opus's drafts with my reviewed labels: kappa 0.99 on has-problem, 95% category match. But I edited pre-filled answers, so this isn't blind and anchoring inflates it; I read it next to the blind calibration (87% / 94% on categories).
8. **Decision: Opus labels alone from now on.** Both blind and reviewed evidence say Opus is steadier than I am on has-problem. Categories were slightly under the bar blind, a risk I accepted with conditions: valid only with the calibrated prompt and category list, recalibrate when they change, and every result on Opus-only labels says so.

**Result**
- **Time saved:** reviewing 159 mostly pre-filled labels instead of labeling 201 from scratch; the owner changed 9 (6%). **How much time this saved was not measured.**
- **Cost:** $3.19 in model costs for calibration plus $3.37 for drafting.
- **Scoring:** the rules were fixed before the new test set was scored.
- **One later rule:** counting support once (S7, M3, G1) moved category match from 90.1% to 91.4%. I adopted 91.4% as the official figure, since support only needs to reach the support team, and report the pre-run 90.1% beside it.
- **Labeling:** future test sets are labeled by Opus alone.
- **Recall on the new test set:** 93% (82 / 88, 95% CI 86–97%), precision 99%, category match rate 90%, all targets met on the point estimate. The interval narrowed from 30 points to 11. Caveats: most reviews are older than 12 months, and since the key's has-problem labels are almost all Opus's, errors Opus and Haiku share wouldn't show.

**What I learned**
For an LLM labeler, agreement with humans isn't enough. Check whether its errors correlate with the model you're evaluating, and if they do, put human review where the shared errors hide. The scoring definition is a product decision too: it should measure what a model can read from the text, not your routing conventions. When you change it, rescore everything and report movement in both directions. Agreement measured on pre-filled labels is not a blind test; decide whether a model can replace a person from the blind numbers. And when one step serves two purposes, don't let the first output make you forget the second.

**2-minute spoken version**
> "My classifier hit 89% recall on the test set, but with only 18 problem reviews the confidence interval was 67 to 97%, so I couldn't tell whether it met a 90% target. To build a larger set, I considered having a stronger model draft labels, but set conditions first: it had to pass calibration against my own labels, and I'd review its work. Opus agreed with me on whether a review reports a problem more than I agreed with myself across two labeling passes, but it was no better than Haiku on categories. More importantly, the two reviews Opus got wrong were the same ones Haiku got wrong, so their errors were correlated. Instead of only checking where the models disagreed, I reviewed where shared errors would hide, starting with every negative review both called fine. While reviewing, I also realized parts of my scoring asked the model to read things the review never says, so I changed those rules, rescored every past run, and reported scores that went up and down. On the new set, with 88 problem reviews, recall came in at 93%, with an interval of 86 to 97%, and all three targets were met. I'm upfront that the key is mostly Opus's judgment, so errors it shares with Haiku wouldn't show. Finally I went back to the review's real purpose, compared Opus's labels with mine alongside the blind calibration, and decided Opus can label future test sets on its own, with its category-level risks and conditions written down."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Isn't changing the scoring after seeing results moving the goalposts? | The first two changes follow from what the text can tell, not from which model wins; they were applied to every past run, moved scores both up and down, didn't change the chosen classifier, and were fixed before test set v2 was scored. One later change (counting support once) came after the run. I adopted it because any support category reaches the same team, and I always show the pre-run score (90.1%) next to the official 91.4%; both clear the 85% target, so the conclusion doesn't depend on it. | 前两处改动的理由是"文本能不能判断"，不是"哪个模型赢"；对所有实验统一重算，分数有升有降，选中的分类器不变，而且在测试集 v2 评分前就定好了。客服算一组是跑分之后才加的。我采用它，是因为任何一个客服类别都会送到同一个团队；同时我总是把考前规则下的 90.1% 和正式的 91.4% 并列写出，两个都超过 85% 的目标，结论不受影响。 |
| You let Opus label alone even though its categories were below your bar. Why? | Has-problem, the primary metric, is solid: Opus agrees with me more than I agree with myself, blind and reviewed. Categories are the weaker layer; I accepted that risk for speed, wrote down the conditions (same prompt and category list, recalibrate on change) and label every Opus-only result as such. | 主指标"有没有问题"很稳：盲测和审核都显示 Opus 比我自己还一致。类别是弱的一层，我为了效率接受了这个风险，写明了条件（同一提示词和类别表，变了就重新校准），并在每个只用 Opus 标签的结果上注明。 |
| Doesn't reviewing pre-filled labels anchor you? | Yes, that's a known risk. The sheet says to read the review and decide before looking at the draft, and the low-star checks use star rating, a signal independent of either model, to choose what to review. | 会，这是已知风险。审核表要求先读评论、自己判断，再看预填答案；挑选审核哪些评论时用的是星级，这个信号和两个模型都无关。 |
| Why are 42 reviews not reviewed? | They are high-star reviews Opus called no-problem, where both models rarely err; a random sample of 20 from that group is reviewed to check that. Their labels are marked so results can be reported with and without them. | 这些是 Opus 判为没问题的高星评论，两个模型在这类评论上很少出错；从这一组里随机抽了 20 条审核，用来验证这一点。它们都做了标记，结果可以分别报告包含和不包含这部分时的数字。 |
| Why does a tie-breaking rule like "tag both" exist at all? | Routing: if a verification complaint could belong to either the Shop or the Ads team, both should see it. That's a dashboard decision, separate from whether the model read the review correctly. | 为了路由：一条认证抱怨可能属于 Shop 或广告团队，就让两边都看到。这是仪表盘的决定，和模型有没有读懂评论是两回事。 |
| How did you know the review agreement wasn't just anchoring? | I didn't, and said so: the 95% from reviewing pre-filled labels is read as an upper bound, and the decision rests on the blind calibration. A 20-review blind re-label would measure the anchoring; I chose not to spend that time. | 我不知道，也如实说明了：审核预填答案得到的 95% 只当作上限；决定依据的是盲测校准。抽 20 条盲标可以量出锚定效应，我选择了不花这个时间。 |
| Did the AI assistant ever skip something important? | Yes: after my review it went straight to scoring the classifier and skipped the labeler comparison, which was the review's main purpose. I caught it, and we ran the comparison before deciding. Since then, one-time steps stop for confirmation. | 有：我审完后它直接去给分类器打分，跳过了标注员对比，而那才是审核的主要目的。我发现后要求补做，再做决定。之后只能做一次的关键步骤都要先停下来确认。 |

---

## Case 7: Choosing the summary model when the judge and the scores both said "tie"

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Prompt frozen | The monthly summary prompt went through 6 versions with owner review; v6 frozen | One point per category, one sentence of ~15 words, at most 20 |
| 2. Two models, same prompt | Sonnet (the planned default) and Haiku wrote the 6 dev months; Sonnet ran twice to measure run-to-run variation | 60 points per run. Only 4 of 60 Sonnet points identical across two runs (7%), mean length difference 2.1 words |
| 3. Code checks | One point per category; at most 20 words | Both 100% on categories. Length: Sonnet 92%, Haiku 100% |
| 4. Hand scoring too big | Blind A/B sheet with 4 Pass/Fail checks (Accurate, Coverage, Readable, Emphasis) | 120 points, about an hour: the owner said it was too many |
| 5. LLM judge instead | Opus scores every point, one at a time, blind to the model; the owner scores 20 points to calibrate it. Bar set before the run: ≥ 85% agreement per check and most owner Fails caught | Judge cost $2.06 |
| 6. Judge failed calibration | Agreement 84%, but it caught only 1 of the owner's 6 Fails and failed 8 points the owner passed: stricter on accuracy and coverage, lenient on readability | Below the bar |
| 7. Owner's call | Use the judge's standard anyway, not the owner's | Recorded as a decision with its caveat |
| 8. Result: a tie | Unblinded the judge's scores | All four checks passed: Sonnet 70%, Haiku 70%. Accurate 93% vs 98%; Coverage 83% vs 78% (both below 90%) |
| 9. A second, independent signal | The owner marked which version they preferred on the 10 calibration blocks, blind | Haiku 6, Sonnet 4 |
| 10. Decision: Haiku | Picked by the kind of error, not the average | Haiku: 1 accuracy error vs Sonnet's 4; always within 20 words; ~$0.002 vs $0.023 per summary |
| 11. Two rules revisited after the results | Owner kept the plural "Merchants report" (a fix would make most points start "A merchant") and counted only explicit "several merchants" as emphasis; lowered the Coverage target from 90% to 80% rather than lengthen points; rejected 75% as fitted to Haiku's score | Emphasis 88% → 98% (Haiku), 95% → 100% (Sonnet); all four 77% vs 75%. Haiku Coverage 78%, still 1 point of 60 below target. Before and after both recorded |
| 12. Test months, run once | Haiku on 6 held-out months, scored by the same judge | Code checks 100%; Accurate 97%, Readable 100%, Emphasis 93%; Coverage 78%, 2 points of 59 below the 80% target, same as dev |

### Where it sits in the project

```
Categories → Labels → Classifier → Test set v2 → [Summaries: prompt → model choice] → Dashboard
                                                                     ▲ this case
```

The summary is the first thing a PM reads on the dashboard. This case decides which model
writes it, and how to evaluate generated text when hand scoring doesn't scale.

### 中文版

**背景（Situation）**
仪表盘每个月有一段 AI 摘要：每个问题类别一句话，约 15 个词，告诉产品经理这个月商家遇到了什么问题。原计划用更强的 Sonnet 写摘要，同时用便宜得多的 Haiku 做对照实验，看 Haiku 够不够用。

**任务（Task）**
在两个模型之间做出可靠的选择。评估生成的文字没有标准答案，而 120 条要点全部手工打分，我做不过来。

**行动（Action）**
1. **先用代码查能查的：**每个类别是否正好一条、长度是否不超过 20 个词。长度这一项 Haiku 100% 达标，Sonnet 92%。
2. **先测噪声：**同一个提示词让 Sonnet 跑两次，60 条里只有 4 条文字完全相同，但长度和强调的判断基本不变。说明这个模型每次换个说法，判断本身是稳定的。
3. **用 Opus 当评委，并事先定好校准标准：**Opus 一次只看一条要点，不知道是哪个模型写的。我先手工打 20 条，用来检验它。及格线在跑之前定好：每项一致率 ≥ 85%，而且我判的 Fail，它要抓到大部分。
4. **评委没通过：**一致率 84%，看起来接近及格线，但我判的 6 个 Fail 它只抓到 1 个，又多判了 8 个我认为没问题的。它查准确和覆盖比我细，查好不好懂比我松。我选择仍然采用它的标准，并把“没通过校准”写进记录。
5. **结果打平，就再找一个独立信号：**两个模型 4 项全过的比例都是 70%。我在那 10 个校准块上盲选更喜欢哪个版本，结果 Haiku 6 次、Sonnet 4 次。
6. **按错误类型做决定：**Haiku 说错的只有 1 条，Sonnet 4 条；Sonnet 漏得少一点（覆盖 83% 对 78%）。对 PM 来说，说错比漏掉更糟：漏掉的问题在要点下面的评论列表里还能看到，说错的信息可能让人去查一个不存在的问题。

**结果（Result）**
- **选了 Haiku：**质量打平，说错得更少，长度全部达标，我自己的盲选也偏向它。每篇摘要约 $0.002，Sonnet 约 $0.023，一年分别约 $0.02 和 $0.27。费用不是决定因素。
- **评估花费：**Opus 评委 $2.06，我手工打分约 20 条，加 10 次偏好选择。
- **覆盖率：**两个模型都低于原定 90% 的目标。一句 20 个词的话，装不下问题很杂的类别里的每一种问题。我没有放宽长度，而是把目标调到 80%，理由是我更看重好读，而且每条要点下面都列着评论。这是看到结果之后调的，所以我拒绝了能让 Haiku 刚好达标的 75%；Haiku 是 78%，仍差 60 条里的 1 条，我如实记录。
- **强调：**我保留了 "Merchants report" 的复数写法（否则大部分要点都会以 "A merchant" 开头），评分时只把 "several merchants" 这类明确说法算作强调。改前改后的分数都记录在案。
- **局限，如实说明：**评委没通过校准；样本小（每个模型 60 条，偏好只有 10 块）；Opus 和 Sonnet 同属一个家族，可能更偏爱 Sonnet 的写法。如果真有这种偏向，打平的结果反而高估了 Sonnet。选择可以低成本撤回：重写一年的摘要不到 $0.30。

**收获**
校准 LLM 评委时，总一致率会骗人：大部分要点都是 Pass，一个几乎什么都判 Pass 的评委也能有 84% 的一致率。真正要看的是它能不能抓到人抓到的错。另外，分数打平时，不要硬找一个赢家，而要看两边犯的是哪种错，哪种错对用户代价更大。最后，我的偏好暴露了一个之前没写下来的标准：有时我宁可要一句好读但漏了点细节的话。

**两分钟口述版（中文）**
> "仪表盘每月有一段 AI 摘要，每个问题类别一句话。我原计划用 Sonnet 写，同时测试便宜得多的 Haiku 够不够用。代码能查的先查：长度上 Haiku 全部达标，Sonnet 92%。人工检查有四项，准确、覆盖、好懂、强调，两个模型一共 120 条要点，我打不过来，所以让 Opus 当评委，我手工打 20 条来校准它，及格线事先定好。结果它的一致率是 84%，看起来不错，但我挑出的 6 个错它只抓到 1 个。这是我学到的一点：大部分要点本来就是对的，所以一致率高不代表评委能找出问题。我还是选择采用它的标准，并把这个局限写进记录。最终两个模型 70% 的要点四项全过，打平。我又在 10 组对比里盲选，6 比 4 偏向 Haiku。最后我按错误类型来决定：Haiku 说错 1 条，Sonnet 说错 4 条。对 PM 来说，说错比漏掉更糟，因为漏掉的问题在下面的评论列表里还能看到。所以选了 Haiku，它的成本也只有 Sonnet 的十分之一左右。两个模型的覆盖率都没到 90%，那是一句 20 个词的长度限制带来的取舍。我没有放宽长度，而是把目标调到 80%，并且如实记录：这是看到结果后调的，Haiku 78% 仍差一点。"

### English version

**Situation**
The dashboard has a monthly AI summary: one sentence of about 15 words per problem category, telling product managers what went wrong for merchants that month. The plan was Sonnet for summaries, with the much cheaper Haiku tested against it to see if it was good enough.

**Task**
Choose between the two models reliably. Generated text has no answer key, and scoring 120 points by hand was more than I could do.

**Action**
1. **Code checks first:** exactly one point per category, and at most 20 words. Haiku kept every point within length; Sonnet 92%.
2. **Noise first:** Sonnet ran twice on the same prompt. Only 4 of 60 points came out word-for-word identical, but length and emphasis barely moved: the model rephrases every run, but its judgments are stable.
3. **Opus as judge, with the bar set in advance:** Opus scored one point at a time without knowing which model wrote it. I scored 20 points myself to check it, against a bar fixed before the run: at least 85% agreement per check, and it must catch most of my Fails.
4. **The judge failed:** 84% agreement looks close, but it caught only 1 of my 6 Fails and failed 8 points I had passed. It was stricter than me on accuracy and coverage, and more lenient on readability. I chose to use its standard anyway and recorded that it had not passed calibration.
5. **A tie, so a second independent signal:** both models passed all four checks on 70% of points. I then picked my preferred version, blind, on the 10 calibration blocks: Haiku 6, Sonnet 4.
6. **Decided by the kind of error:** Haiku made 1 accuracy error to Sonnet's 4; Sonnet missed slightly less (coverage 83% vs 78%). For a PM a wrong point is worse than a missing one: a missing problem still shows in the review list under the point, while a wrong one can send someone to investigate a problem that doesn't exist.

**Result**
- **Haiku chosen:** tied on quality, fewer wrong statements, always within length, and my blind preference leaned its way. About $0.002 per summary vs $0.023 for Sonnet, roughly $0.02 vs $0.27 a year, so cost was not the deciding factor.
- **Evaluation cost:** $2.06 for the Opus judge, about 20 points scored by hand, plus 10 preference picks.
- **Coverage:** both models fell below the original 90% target. One 20-word sentence can't name every kind of problem in a busy category. Rather than lengthen points, I lowered the target to 80%, because I value readability and every point has its reviews right under it. Since that came after the results, I rejected 75%, which would have made Haiku pass exactly; Haiku sits at 78%, one point of 60 short, and that's on record.
- **Emphasis:** I kept the plural "Merchants report" (otherwise most points would start "A merchant") and count only explicit claims like "several merchants" as emphasis. Scores before and after are both recorded.
- **Limits, stated plainly:** the judge failed calibration; samples are small (60 points per model, 10 blocks for preference); Opus is in Sonnet's model family and may favor its style, which would make the tie flatter Sonnet if anything. The choice is cheap to reverse: rewriting a year of summaries costs under $0.30.

**What I learned**
When calibrating an LLM judge, overall agreement is misleading: most points pass, so a judge that passes almost everything still scores 84%. What matters is whether it catches the errors a person catches. When scores tie, don't force a winner from the average; look at which kind of error each side makes and what it costs the user. And my own preference surfaced a standard I hadn't written down: sometimes I'd rather have a readable sentence that drops a detail.

**2-minute spoken version**
> "The dashboard has a monthly AI summary, one sentence per problem category. I planned to use Sonnet and tested whether the much cheaper Haiku was good enough. Code checked what it could: Haiku kept every point within 20 words, Sonnet 92%. The human checks were accuracy, coverage, readability and emphasis, and with 120 points across both models that was more than I could score, so I used Opus as a judge and scored 20 points myself to calibrate it, against a bar set in advance. It agreed with me 84% of the time, which sounds fine, but it caught only 1 of the 6 errors I found. That was the lesson: most points are fine, so high agreement doesn't mean a judge finds problems. I still chose to use its standard and recorded the limitation. Both models passed all four checks on 70% of points, a tie. In 10 blind comparisons I preferred Haiku 6 to 4. Then I decided by the kind of error: Haiku stated something wrong once, Sonnet four times, and for a PM a wrong point is worse than a missing one, because a missing problem still shows in the review list underneath. So we went with Haiku, at about a tenth of the cost. Both models fell short of 90% on coverage because of the 20-word limit. Rather than lengthen the points I lowered the target to 80%, and I say openly that I did it after seeing the results and that Haiku, at 78%, is still just below."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why use a judge that failed your own calibration bar? | Time: the alternative was an hour of hand scoring. The decision didn't rest on the judge alone: the judge's scores tied, my blind preference leaned to Haiku, and the code checks favored Haiku on length. And the choice is cheap to reverse. I record the judge's failure next to every number it produced. | 为了省时间，否则要手工打一小时。而且决定不只靠评委：评委的结果是打平，我的盲选偏向 Haiku，代码检查的长度也是 Haiku 更好。这个选择撤回的成本也很低。评委没通过校准这件事，和它给出的每个数字写在一起。 |
| How would you fix the judge? | Tighten readability (it passed every point I failed), say plainly that a plural subject alone isn't an emphasis claim, then validate on a fresh sample, not the 20 points I tuned it on. | 收紧“好懂”的标准（我判 Fail 的它全判了 Pass）；写清楚复数主语本身不算强调；然后在新抽的样本上验证，而不是在拿来调提示词的那 20 条上验证。 |
| Isn't Opus biased toward Sonnet? | Possibly, same family. If so, the tie overstates Sonnet, which supports choosing Haiku. A judge from another model family would remove it, but this project uses only Claude models. | 有可能，同一个家族。如果有偏向，打平的结果反而高估了 Sonnet，更支持选 Haiku。换一个其他家族的评委可以消除这个问题，但本项目只用 Claude 模型。 |
| Why does accuracy matter more than coverage? | Because of the page design: every point has its reviews listed right under it, so a missed problem is still one glance away. A wrong statement is read as fact. | 因为页面设计：每条要点下面都列着对应的评论，漏掉的问题看一眼就能找到；说错的话会被当成事实。 |
| 60 points per model is small. Is the tie real? | It's a tie within noise: differences are 3–4 points of 60 per check, and a re-run of the same prompt changes almost every sentence. I wouldn't claim either model is better; I claim Haiku is not worse where it matters. | 这是噪声范围内的打平：每项只差 60 条里的 3–4 条，同一个提示词重跑，几乎每句话都会变。我不会说哪个模型更好，只说在关键的地方 Haiku 不比 Sonnet 差。 |
| You lowered the coverage target after seeing the scores. Isn't that moving the goalposts? | It was decided after the results, and I say so. The reason is the page design and my own readability preference, not the score: I rejected 75%, which would have made Haiku pass, and Haiku at 78% is recorded as just below 80%. The test months, scored once, are the official result. | 是看到结果后定的，我会直接说明。理由是页面设计和我对好读的偏好，不是分数本身：能让 Haiku 刚好达标的 75% 我没有选，Haiku 78% 也如实记为略低于 80%。正式成绩以只跑一次的测试月为准。 |
| Did you measure Haiku's thinking cost? | Yes: Haiku writes about 3,100 output tokens per summary (it thinks first) vs Sonnet's 1,400, and is still about 10× cheaper. Its first run was cut off at a 4,000-token limit; raising it fixed that. | 测了：Haiku 每篇摘要约输出 3,100 个 token（它会先思考），Sonnet 约 1,400，Haiku 仍然便宜约 10 倍。第一次跑时被 4,000 的输出上限截断，调高上限后解决了。 |

---

## Case 8: A prompt fix that made things worse, and keeping only the parts that worked

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. v1–v4 | Monthly summary prompt iterated with owner review after each version: v1 retold reviews (too long) → v2 one sentence ≤ 15 words, but kept only one problem → v3 name the overall issue and its kinds → v4 single-review categories summarized, not retold | ~$0.25 of Sonnet runs on dev months; v4: 0 of 61 points over 20 words |
| 2. Owner review of v4 | Six problems listed: points restated the category name ("X issues include…"), passive voice, countries generalized away, invented technical terms, an invented link between a review and a second category, unclear wording | 6 fixes requested |
| 3. v5: all six fixes at once | Start with the problem; active voice with merchant or product as subject; keep countries; plain words; no invented links | Run on 6 dev months, $0.13 |
| 4. v5 fixed the flagged cases… | The specific examples the owner flagged were fixed | All but one |
| 5. …but broke the whole | The active-voice rule chopped points into fragments and changed meaning: a worry written as fact ("hands business and customer data to unknown parties"), cause and effect cut apart ("Customers get free shipping on orders the merchant then cancels"), an unclear "it" ("Puerto Rico residents can't fill it out") | 10 of 61 points over 20 words (v4: 0) |
| 6. Owner's verdict: v5 worse overall | Instead of patching v5, go back to v4 and add only the v5 fixes that worked | — |
| 7. v6 | v4 base + no restated category name, no invented technical terms, no invented links; plus new rules: one sentence, countries only when the problem depends on the region, worries stay worries, cause-effect chains stay whole, "a form" instead of an unclear "it" | $0.14; 5 of 60 points over 20 words; side-by-side v4 vs v6 file for review |
| 8. Frozen | Owner accepted v6 as is; it became the prompt for the model comparison (case 7) and the test months | Test months: Accurate 97%, Readable 100% |

### Where it sits in the project

```
Categories → Labels → Classifier → Test set v2 → [Summaries: prompt → model choice] → Dashboard
                                                          ▲ this case (before case 7)
```

The summary is the first thing a PM reads on the dashboard. This case is about writing its prompt: how a list of reasonable fixes, applied together, made the output worse, and how the version that shipped was assembled from what actually worked.

### 中文版

**背景（Situation）**
仪表盘每月有一段 AI 摘要，每个问题类别一句话。提示词已经迭代到 v4，每版我都审过。v4 还有 6 个具体问题，比如要点开头重复类别名（"X issues include…"）、用被动语态、把国家名概括掉、编出技术词，还把一条评论硬连到另一个类别上。

**任务（Task）**
把这 6 个问题修掉，同时不破坏 v4 已经做好的部分：v4 的 61 条要点全部在 20 个词以内，而且意思准确。

**行动（Action）**
1. **v5 一次加了 6 条规则**，其中一条是"用主动语态，主语是商家或产品"。在 6 个开发月份上跑了一遍，花 $0.13。
2. **逐条核对我标出来的例子：**几乎都修好了。
3. **再读全部输出，而不只是我标的例子，**发现整体变差了：
   - 主动语态这条规则把一句话切成好几个碎片，意思也变了。
   - 一条担心被写成了事实："The app … hands business and customer data to unknown parties"。原评论只是商家担心。
   - 因果被切断了："Customers get free shipping on orders the merchant then cancels"，读起来像商家故意取消订单。
   - 出现了指代不明的 "it"："Puerto Rico residents can't fill it out"。
   - 超过 20 个词的要点从 0 条变成 10 条。
4. **不在 v5 上继续打补丁，**而是退回 v4，只把 v5 里确实有效的 3 条修正加回去，再补上 v5 暴露出来的规则：一句话写完；只在问题和地区有关时才写国家；担心就写成担心；因果链要完整；不说清楚是什么时，写 "a form" 而不是 "it"。
5. **v6 和 v4 做成并排对照表**给我审，花 $0.14。超过 20 个词的要点 5/60，比 v5 少一半，几处意思被改的地方都恢复了。

**结果（Result）**
- v6 当天冻结，后面的模型对比（案例 7）和测试月都用它。
- 测试月结果：准确 97%，好读 100%。
- 整个提示词迭代花费约 $0.5。

**收获**
- 一次加 6 条规则，好的坏的就分不清。
- 只核对自己标出的例子，会漏掉新出现的问题：要读全部输出。
- 一条规则（主动语态）本身没错，但放进"一句话、20 个词以内"的限制里，就会逼模型去拆句子、改意思。
- 退回上一个好版本，只挑有效的改动加回去，比在坏版本上继续补更快，也更可靠。

**两分钟口述版（中文）**
> "仪表盘的月度摘要是每个问题类别一句话。提示词迭代到第 4 版时，我挑出 6 个具体问题，比如重复类别名、被动语态、编出技术词。第 5 版把 6 条修正一次全加上了。我先核对自己标的例子，几乎都修好了。但我又把全部输出读了一遍，发现整体反而变差：'用主动语态'这条规则把句子切成碎片，还改了意思。有一条只是商家担心数据泄露，被写成了'这个应用把数据交给陌生人'；还有一条把因果切断，读起来像商家故意取消订单。超过 20 个词的要点也从 0 条变成了 10 条。我没有继续在第 5 版上打补丁，而是退回第 4 版，只把确实有效的 3 条修正加回去，再补几条新规则，比如担心要写成担心、因果要完整。第 6 版和第 4 版做成并排对照，我审过后就冻结了。后来在测试月上，准确率 97%，好读 100%。我学到两点：一次只改一类东西，以及每次都要读全部输出，而不只是自己标过的例子。"

### English version

**Situation**
The dashboard has a monthly AI summary, one sentence per problem category. The prompt was at v4, each version reviewed by me. v4 still had six specific problems: points restated the category name ("X issues include…"), used passive voice, generalized countries away, invented technical terms, and linked a review to a second category it didn't belong to.

**Task**
Fix the six problems without breaking what v4 did well: all 61 points within 20 words, and accurate.

**Action**
1. **v5 added all six rules at once**, including "use active voice with the merchant or product as subject". Run on the 6 dev months for $0.13.
2. **Checked the examples I had flagged:** almost all were fixed.
3. **Then read all of the output, not just my examples,** and it was worse overall:
   - The active-voice rule chopped points into fragments and changed their meaning.
   - A worry became a fact: "The app … hands business and customer data to unknown parties", where the merchant had only said they were worried.
   - Cause and effect were cut apart: "Customers get free shipping on orders the merchant then cancels" reads as if the merchant cancels orders on purpose.
   - An unclear "it" appeared: "Puerto Rico residents can't fill it out."
   - Points over 20 words went from 0 to 10.
4. **I didn't patch v5.** I went back to v4, added back only the three v5 fixes that worked, plus rules v5 had exposed: one sentence; countries only when the problem depends on the region; worries stay worries; cause-and-effect chains stay whole; "a form" instead of an unclear "it".
5. **Reviewed v6 against v4 side by side** ($0.14): 5 of 60 points over 20 words, half of v5, and the changed meanings were restored.

**Result**
- v6 was frozen the same day and used for the model comparison (case 7) and the held-out test months: Accurate 97%, Readable 100%.
- The whole prompt iteration cost about $0.5.

**What I learned**
- Six rule changes at once make it impossible to tell which helped and which hurt.
- Checking only the examples you flagged misses new failures; read all the output.
- A reasonable rule (active voice) can backfire under a tight constraint (one sentence, 20 words) by forcing the model to split sentences and shift meaning.
- Going back to the last good version and adding only what worked was faster and safer than patching the broken one.

**2-minute spoken version**
> "The dashboard's monthly summary is one sentence per problem category. At version 4 of the prompt, I listed six specific problems, like restating the category name, passive voice and invented technical terms. Version 5 added all six fixes at once. When I checked my flagged examples, almost all were fixed. But I also read the whole output, and it was worse: the 'use active voice' rule chopped sentences into fragments and changed their meaning. A merchant's worry about data became 'the app hands data to unknown parties'; another point cut cause from effect so it sounded like merchants cancel orders on purpose. Points over 20 words went from zero to ten. Instead of patching version 5, I went back to version 4, kept only the three fixes that worked, and added rules version 5 had exposed, like 'a worry stays a worry' and 'keep cause and effect together'. I reviewed version 6 side by side with version 4 and froze it. On held-out test months it scored 97% accurate and 100% readable. Two lessons: change one kind of thing at a time, and always read the full output, not just the examples you flagged."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why not test each of the six fixes separately? | It would have been cleaner. I bundled them because each looked like a simple style fix. The lesson I took is the same as in classification (case 4): one change per round, especially when a rule can interact with a hard length limit. | 分开测更干净。当时打包，是因为每条看起来都只是小的文风修正。这和分类实验（案例 4）是同一个教训：每轮只改一处，尤其是规则可能和严格的长度限制互相影响的时候。 |
| How did you notice the regression if your examples were fixed? | I read every point of the six dev months, not only the flagged ones, and compared word counts with v4 automatically. The meaning changes only show when you read the reviews next to the points. | 我读了 6 个开发月的每一条要点，不只看标出来的例子，并且自动对比了和 v4 的字数。意思被改这种问题，只有把要点和原评论放在一起读才看得出来。 |
| Why is "a worry written as fact" serious? | It's a false claim about the product. A PM might escalate a data-sharing incident that never happened. For this dashboard a wrong point is worse than a missing one. | 这是对产品的错误陈述，PM 可能会去上报一个根本没发生的数据泄露。对这个仪表盘来说，说错比漏掉更糟。 |
| Would a stronger model have avoided this? | v5 already ran on Sonnet. The problem was the instruction, not model strength: the rules conflicted under the length limit. | v5 用的已经是 Sonnet。问题在指令本身，不在模型强弱：这些规则在长度限制下互相冲突。 |
| How do you prevent this in the future? | Change one kind of rule per version, compare against the last good version side by side, check length automatically, and read the full output before freezing. | 每版只改一类规则；和上一个好版本并排对比；长度自动检查；冻结前读完全部输出。 |

---

## Case 9: From an "AI-looking" mockup to a design system, and keeping design decisions from getting lost

### What happened (timeline)

| Step | What was done | Key numbers / facts |
| --- | --- | --- |
| 1. Mockup v2 (Nov 5) | Monthly dashboard drawn on a design canvas with real data | Rounded cards everywhere, pale gray page, teal accent |
| 2. "Looks AI-made" (Nov 6) | Owner wanted a real visual identity; there was no design system to pick from | 0 design systems on the account |
| 3. Owner builds a design system | "Creator Commerce": colors, type, spacing, radii and components read from the computed styles of public TikTok Shop and TikTok for Business pages (no logos or trademarks) | Token file + 5 components |
| 4. Apply it to a data tool | Brief: compact sizes (14px body, 36px buttons, 4–8px radius), red only for the main action and alerts, missing components built from the same tokens and listed | 10 new components listed for the owner |
| 5. Area colors, decided on contrast | The system had no colors for three product areas. Options A (keep old), B (pale tints), C (darkened tints); pale tints are invisible as chart bars (1.1–1.2:1 on white). Owner chose D: pale tints for bands, the same hues ~15% desaturated for bars | Each bar color ≥ 3:1 on white |
| 6. "Like blank paper" | The faithful restyle was too plain for the owner: borders, card layout and color returned; gray chart bars replaced (green for volume, slate blue for problems, violet for negative reviews, chosen so problem charts read "more serious" than volume) | 3 chart colors, none red |
| 7. Website style (v2) | Black header and footer, tinted KPI cards, section titles with black icon tiles and cyan line icons | — |
| 8. The lost decisions (v3) | A new app-frame version, made in a separate chat, dropped the agreed look and put summary and reviews side by side. Owner: "everything I said was for nothing" | Rebuilt as v3 structure + v2 look; every visual decision written into the project file as a checklist |
| 9. Polishing by comments | Summary above reviews (never side by side); narrow screens: General App Issue goes under the shorter of the first two columns; chart captions explain the concept, not the chart; logo; sidebar fixed so "View app listing" is always on the first screen | ~40 canvas versions over two days |

### Where it sits in the project

```
… → Summaries → [Dashboard: design → prototype → build] → Publish
                       ▲ this case
```

The data pipeline was done and measured; this case is about turning it into a page a PM wants to open, and about managing design decisions across many rounds of feedback.

### 中文版

**背景（Situation）**
数据流程已经做完并测过：评论分类、月度摘要。仪表盘原型（v2）能用，但一看就是 AI 生成的样子：到处是圆角卡片、浅灰背景、青色点缀。我想要有明确视觉风格的产品界面。

**任务（Task）**
给仪表盘定一套视觉语言，在几十轮修改里保持一致，并且要适合数据密集的内部工具。

**行动（Action）**
1. **先建设计系统，再改页面。**账号里没有现成的设计系统。我从 TikTok Shop 和 TikTok for Business 的公开页面里读取实际的颜色、字号、圆角和按钮尺寸，整理成 Creator Commerce：一套 token 加 5 个组件，不含任何 logo 或商标。
2. **把营销站的风格改成工具的密度：**正文 14px、按钮 36px、圆角 4–8px；红色只给主操作和提醒。设计系统里没有的组件，用同一套 token 做出来列给我，由我决定要不要收进系统。最后一共列了 10 个。
3. **颜色按对比度定，不按感觉定。**三个产品 area 需要颜色，但设计系统的浅色 tint 做柱状图时，和白底的对比只有 1.1–1.2:1，几乎看不见。我比较了几个方案，最后定为 D：色带用浅色 tint，柱子用同一色相、饱和度降低约 15% 的中间色，每个颜色和白底的对比都 ≥ 3:1。
4. **照规范改出来的第一版太素（"像一张白纸"），我就逐条加回来：**边框和卡片、网站风格的黑色页头、浅色 KPI 卡、图表颜色。图表颜色也有含义：评论量用绿色，问题评论用更"严肃"的深石板蓝，差评用灰紫色，都不用红色。
5. **处理"决定丢失"：**另一个对话里做出的 v3 换成了侧栏应用框架，却丢掉了之前定好的卡片颜色和网站风格，还把总结和评论改成左右排列。我当时的原话是"说的一堆东西全都白说了"。补救办法是：采用 v3 的结构加 v2 的视觉，把每一条视觉决定写进项目文档（CLAUDE.md），作为任何人改画板之前都要对照的清单。
6. **在画布上用评论逐条打磨，规则当场记下：**
   - 总结永远在评论上方，不左右并排。
   - 屏幕窄时，General App Issue 放到前两栏里较短的那一栏下面。
   - 图表说明解释"这个指标是什么"，而不是复述图上的数字。
   - "View app listing"按钮在任何浏览器高度下都要出现在第一屏。

**结果（Result）**
- 一个设计已经定型的可点击原型：侧栏、Overview、Trends、How it works 四个页面，全部用真实数据。
- 设计系统和颜色都有对比度依据。
- 每条设计决定都记在项目文档里，不会再随着换一个对话就丢失。
- 两天里大约发布了 40 个画布版本。

**收获**
- **设计系统让"好不好看"变成"有没有按 token 来"**，讨论更快。但完全照规范做可能太素，品味还是要人来定。
- **颜色是数据的一部分：**先算对比度，再谈审美。
- **决定要写下来，放在所有参与者都会读的地方。**否则换一个工具或一段对话，之前的反馈就白给了。这和评估里"规则写进类别文档"是同一个道理。

**两分钟口述版（中文）**
> "数据流程做完以后，我的仪表盘原型能用，但一看就是 AI 生成的：到处是圆角卡片和浅灰背景。我先建了一套设计系统，从 TikTok 卖家站和广告站的公开页面读出颜色、字号、圆角，整理成 token 和组件，再按数据工具的密度去用它：正文 14px、按钮 36px、红色只给主操作。三个产品 area 的颜色，我先算对比度：设计系统的浅色做柱子，和白底的对比只有 1.1 比 1，根本看不见。所以色带用浅色，柱子用同色相的中间色，都保证 3 比 1 以上。完全照规范做出来太素，我就逐条加回边框、卡片、黑色页头和有含义的图表颜色。最大的教训是后来：另一个对话做的新版本把这些决定全丢了。我把每一条视觉决定写进项目文档，作为改设计前必须对照的清单，再在画布上逐条评论打磨，两天大约 40 个版本。现在原型已经定型，下一步是补边界情况，然后开发。"

### English version

**Situation**
The data pipeline was built and measured: review classification and monthly summaries. The dashboard mockup (v2) worked, but it looked AI-generated: rounded cards everywhere, a pale gray page, a teal accent. I wanted a product with a clear visual identity.

**Task**
Set a visual language for the dashboard, keep it consistent through dozens of revisions, and make it fit a data-dense internal tool.

**Action**
1. **Built a design system before restyling the page.** There was none to pick from. I read the actual colors, type sizes, radii and button sizes from the public TikTok Shop and TikTok for Business pages and turned them into "Creator Commerce": tokens plus 5 components, with no logos or trademarks.
2. **Adapted a marketing style to tool density:** 14px body, 36px buttons, 4–8px radius, red only for the main action and alerts. Components the system lacked were built from the same tokens and listed for me to decide whether they go back into the system: 10 in total.
3. **Chose colors by contrast, not by feel.** The three product areas needed colors, but the system's pale tints are nearly invisible as chart bars (1.1–1.2:1 on white). I compared options and chose D: pale tints for headings, the same hues desaturated about 15% for bars, each at least 3:1 on white.
4. **The faithful restyle was too plain ("like blank paper"),** so I added back, one by one, borders and cards, a black website-style header, tinted KPI cards, and chart colors with meaning: green for volume, a more "serious" slate blue for problem reviews, violet for negative reviews, never red.
5. **Dealt with lost decisions.** A v3 built in a separate chat switched to an app frame with a sidebar, but dropped the agreed card colors and website look and put the summary and reviews side by side. My words at the time: "everything I said was for nothing." The fix: v3's structure with v2's look, and every visual decision written into the project file (CLAUDE.md) as a checklist to read before anyone changes a board.
6. **Polished through canvas comments, recording each rule on the spot:**
   - The summary always sits above the reviews, never beside them.
   - On narrow screens, General App Issue goes under the shorter of the first two columns.
   - Chart captions explain the concept, not the numbers on the chart.
   - "View app listing" is on the first screen at any browser height.

**Result**
- A clickable prototype with a settled design: sidebar plus Overview, Trends and How it works pages, all on real data.
- A design system and colors backed by contrast checks.
- Every design decision written down in the project file, so it no longer gets lost when the work moves to another chat.
- About 40 canvas versions over two days.

**What I learned**
- **A design system turns "do I like it" into "does it follow the tokens",** which speeds up discussion. But applying it to the letter can be too plain; taste is still a human call.
- **Color is part of the data:** check contrast first, then argue about looks.
- **Write decisions down where everyone working on the design will read them.** Otherwise switching tools or conversations throws the earlier feedback away. It's the same lesson as writing labeling rules into the category document during evaluation.

**2-minute spoken version**
> "Once the data pipeline was done, my dashboard mockup worked but looked AI-generated: rounded cards and a pale gray page everywhere. I first built a design system, reading colors, type sizes and radii from TikTok's public seller and ads pages into tokens and components, then applied it at a data tool's density: 14-pixel body text, 36-pixel buttons, red only for the main action. For the three product areas I checked contrast first: the system's pale tints are about 1.1 to 1 against white as chart bars, basically invisible. So headings use the pale tints and bars use mid-tones of the same hues, all above 3 to 1. Applied to the letter it looked too plain, so I added back borders, cards, a black header and chart colors with meaning. The biggest lesson came later: a new version built in another chat dropped all of those decisions. I wrote every visual decision into the project file as a checklist to read before changing the design, then polished through canvas comments, about 40 versions in two days. The design is now settled; next are the edge cases, then development."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Isn't copying TikTok's style a problem? | The system takes measured values (colors, sizes, radii) from public pages and leaves out every logo, wordmark and trademark; the logo on the dashboard is our own. For an internal tool used by TikTok PMs, a familiar look is a feature. | 只从公开页面取了数值（颜色、尺寸、圆角），没有用任何 logo、字标或商标；仪表盘上的 logo 是自己设计的。对给 TikTok PM 用的内部工具来说，风格熟悉反而是优点。 |
| Why 3:1 for chart colors? | It's the common accessibility guideline for non-text graphics such as bars and icons (WCAG); text needs 4.5:1. | 这是无障碍规范（WCAG）对柱子、图标这类非文字图形的常用要求；文字要 4.5:1。 |
| Why not just let the designer decide? | I was the product owner and there was no designer. I made product calls (structure, what each section must show) and used the design system and contrast checks so visual calls weren't pure taste. | 我是产品负责人，项目没有设计师。我做产品层面的决定（结构、每块必须显示什么），视觉层面用设计系统和对比度来约束，不完全靠个人喜好。 |
| How did you handle feedback that contradicted earlier decisions? | Asked which one wins and wrote down the newer one, with the date and reason, replacing the old line. E.g. "no captions that repeat the chart" was refined into "captions explain the concept". | 先问清楚以哪个为准，再把新的决定连同日期和理由写下来，替换旧的那条。比如"不要复述图表的说明"后来细化成了"说明要解释概念"。 |
| What would you do differently? | Write the decision checklist from the first mockup, not after decisions got lost, and give every tool or session that touches the design the same file. | 从第一个原型起就写决定清单，而不是等决定丢了才写；所有动设计的工具和对话都读同一个文件。 |

---

## Case 10: An AI design critique, and turning my taste into written standards

### What happened (timeline)

| Step | What was done | Key numbers / facts |
| --- | --- | --- |
| 1. Brief for a reviewer (Nov 7) | With the design settled (case 9), I wrote a brief (`docs/design-review-brief.md`) and had a sub-agent review the prototype as a senior product and content designer. It played the live prototype, read the source, PRD and decision log, and changed nothing | Output: `docs/design-review-2026-11-07.md` and `docs/copy-and-tooltips-2026-11-07.md` |
| 2. What it found | Findings ordered by severity, a top-5 list, and challenges to decisions already made. Its verdict: the weak spots were counting and wording, not visual taste | 43 numbered findings, 4 challenges. E.g. "6 reviews" next to an area could be read as all reviews; "a problem" was described three different ways across pages |
| 3. I chose, it didn't (Nov 9–10) | Asked for the review in both languages, then picked item by item, making the product calls inside each fix | Applied top changes 1–4 and findings 1.2, 2.11, 2.15, 3.5, 3.7, 5.13 and challenge C2; left change 5 (How it works) and challenges C1, C3, C4 open. Each fix checked in the browser |
| 4. One fix backfired | A per-review "Find on Shopify" link, added from finding 2.6, landed on the wrong page when I clicked it | Review 2100480: linked to page 376, actually on page 365. Link removed |
| 5. "Not professional" | I rejected every Trends chart description. The first rewrite started before I had seen the text, so I stopped it and set a rule: copy comes as a table (current → proposed), and goes on the page only after I approve it | 7 descriptions rewritten in one shared pattern; cut internal facts such as "About 3 in 10 include text; only those can describe a problem" |
| 6. Taste into rules (Nov 10) | Asked for my design and copy requirements to be written as a reusable standard, read before any UX, copy or critique work | `docs/design-standards.md`: 4 parts (how we work, copy, visual design, critique); every rule names the case it came from |
| 7. First use (Nov 11) | Checking the docs against the standard found the page breaking its own rule: the summary line said "picked out by AI", the standard says "identified", and Trends already said "identified" | Changed to "identified and summarized by AI" on every board |

### Where it sits in the project

```
… → Summaries → [Dashboard: design → review → standards → build] → Publish
                                    ▲ this case
```

After the look was settled (case 9) and before building the real site: the step that checks the design with fresh eyes and turns the owner's judgment into rules the build and later pages (Ask AI, How it works) must follow.

### 中文版

**背景（Situation）**
仪表盘的设计已经定型（案例 9）：可点击原型，四个页面，全部真实数据。但我自己看了几十轮，已经看不出问题了。项目里也没有设计师。

**任务（Task）**
在开发之前，用新的眼光检查一遍设计和文案，并且让我的判断标准不只停留在一次次的评论里。

**行动（Action）**
1. **请 AI 当独立评审，但只让它看、不让它改。**我写了一份评审说明，让一个子代理扮演资深产品设计师兼文案设计师：实际点击原型，读源代码、PRD 和决定记录，按严重程度列出问题，还可以质疑已经定好的决定。它不能改任何文件。
2. **它找出的主要不是审美问题，而是"数"和"字"：**一共 43 条发现和 4 条质疑。比如区域旁边写"6 reviews"，读者会以为是全部评论，其实是有问题的评论；"什么算一个问题"在三个页面有三种说法。
3. **由我来挑，不是照单全收。**我让它出中英双语版，逐条决定：前 5 项里做了 4 项，另外做了 6 条单项发现，4 条质疑里接受了 1 条（KPI 卡片不再借用区域的颜色）。每条修复里的产品判断（比如问题定义的措辞、窄屏用下拉框）都由我定。剩下的明确记为"未处理"。每改一处都在浏览器里验证。
4. **有一条修复做坏了，我就撤掉。**根据评审第 2.6 条，每条评论加了"Find on Shopify"链接。我点了一下，发现评论 2100480 应该在第 365 页，链接却指向第 376 页。做不准的功能不如不做，于是删掉。
5. **给文案定流程。**Trends 的每段图表说明我都觉得不专业。第一次重写还没让我看就开始改，我叫停并定了规矩：文案先以"现在 → 建议"的表格给我，我批准后才上页面；只解释图表衡量什么，不写内部信息（比如"大约 3 成评论有文字，只有这些能描述问题"）。7 段说明按同一个句式重写。
6. **把品味写成标准。**我让 Claude 把我在 Overview 和 Trends 上提过的所有要求，整理成 `docs/design-standards.md`：工作方式、文案、视觉、设计评审四部分，每条规则都写明来自哪个具体案例。以后任何设计、文案或评审工作，开始前都要先读它。

**结果（Result）**
- 开发前修掉了计数和措辞上的混乱，以及几个真实的 bug（比如数值 0 也画了柱子、某个宽度下侧栏占满整屏）。
- 一份可复用的设计与文案标准，覆盖之后的 Ask AI 和 How it works 页面。
- 标准第二天就派上用场：检查文档时发现，总结说明写的是"picked out by AI"，而标准要求、Trends 页也用的是"identified"。已统一改成"identified and summarized by AI"。
- 尚未测量：标准能让后续页面少几轮修改，要等 How it works 和 Ask AI 做完才知道。

**收获**
- **AI 评审擅长发现做的人已经看不见的东西，**尤其是数字和用词的一致性。但它的建议仍需要人判断：有一条修复反而做坏了。
- **评审只出意见，决定权留在产品负责人。**接受什么、拒绝什么、哪些暂缓，都要写下来。
- **品味只有写成规则，才能交给别人（或下一个 AI 对话）。**这和案例 9 "决定要写下来"一脉相承，更进一步：不只记决定，还记做决定的标准。

**两分钟口述版（中文）**
> "仪表盘设计定型以后，我自己已经看了几十轮，看不出问题了，项目里也没有设计师。所以我写了一份评审说明，让一个 AI 子代理扮演资深产品和文案设计师，实际点击原型，读代码和需求文档，只出意见、不改文件。它给了 43 条发现和 4 条对已定决定的质疑。有意思的是，主要问题不在审美，而在数字和用词：区域旁边写'6 reviews'，读者会以为是全部评论；'一个问题'在三个页面有三种说法。我逐条决定改哪些，前 5 项改了 4 项，质疑只接受 1 条，其余明确记为暂缓。有一条修复做坏了：给每条评论加的 Shopify 链接，我点了发现页码不对，就删掉了。文案上我也定了流程：先给我看对照表，批准后才上页面。最后我把这些要求整理成一份设计标准，每条规则都写明来源，以后做设计前必须先读。第二天它就抓出一处页面和标准不一致的用词。我的收获是：AI 评审能补上做的人的盲区，但决定权要留在自己手里；品味只有写成规则，才能交给别人或下一个 AI 对话。"

### English version

**Situation**
The dashboard design was settled (case 9): a clickable prototype with four pages on real data. After dozens of rounds I could no longer see its problems, and the project had no designer.

**Task**
Before development, check the design and copy with fresh eyes, and make my judgment last longer than a stream of individual comments.

**Action**
1. **Used an AI as an independent reviewer that could look but not touch.** I wrote a review brief and had a sub-agent act as a senior product and content designer: it clicked through the prototype, read the source, PRD and decision log, ranked findings by severity, and was allowed to challenge decisions already made. It could not change any file.
2. **Its main findings were about counting and wording, not taste:** 43 findings and 4 challenges. For example, "6 reviews" next to an area reads as all reviews when it means problem reviews, and "a problem" was described three different ways on three pages.
3. **I chose; I didn't accept everything.** I asked for a bilingual version and decided item by item: 4 of the top 5 changes, 6 individual findings, and 1 of the 4 challenges (KPI cards stopped borrowing the area colors). The product calls inside each fix, such as the wording of the problem definition or a dropdown on narrow screens, were mine. Everything else is recorded as open. Each change was checked in the browser.
4. **One fix backfired, so I removed it.** Following finding 2.6, each review got a "Find on Shopify" link. When I clicked one, review 2100480 sat on page 365, but the link pointed to page 376. A feature we can't make accurate is worse than none, so it went.
5. **Set a process for copy.** I found every Trends chart description unprofessional. The first rewrite started before I had seen the text, so I stopped it and set the rule: copy comes to me as a table (current → proposed) and goes on the page only after I approve it. It says what a chart measures, with no internal facts such as "About 3 in 10 include text; only those can describe a problem." The 7 descriptions were rewritten in one shared pattern.
6. **Turned taste into a standard.** I had Claude write up every requirement I'd given on Overview and Trends as `docs/design-standards.md`, in four parts: how we work, copy, visual design, and critique. Each rule names the case it came from. Any future design, copy or review work starts by reading it.

**Result**
- Counting and wording confusion fixed before development, plus several real bugs (a zero drawn as a bar, a sidebar filling the whole screen at one width).
- A reusable design and copy standard that covers the pages still to come, Ask AI and How it works.
- It paid off the next day: checking the docs found the summary line saying "picked out by AI" while the standard, and the Trends page, say "identified". Now "identified and summarized by AI" everywhere.
- Not yet measured: whether the standard means fewer rounds on later pages. We'll know after How it works and Ask AI.

**What I learned**
- **An AI reviewer catches what the builder no longer sees,** especially consistency of numbers and words. But its suggestions still need judgment: one fix made things worse.
- **The reviewer advises; the product owner decides,** and what was accepted, rejected or deferred gets written down.
- **Taste only transfers once it's written as rules,** to another person or to the next AI session. This goes one step past case 9: not just recording decisions, but the standards behind them.

**2-minute spoken version**
> "Once the dashboard design was settled I'd looked at it for dozens of rounds and couldn't see its problems anymore, and there was no designer on the project. So I wrote a review brief and had an AI sub-agent act as a senior product and content designer: it clicked through the prototype, read the code and the spec, and gave opinions without changing anything. It came back with 43 findings and 4 challenges to decisions I'd already made. Interestingly, the main issues weren't visual taste but numbers and words: '6 reviews' next to an area reads as all reviews when it means problem reviews, and 'a problem' was described three ways on three pages. I decided item by item: four of the top five changes, only one of the challenges, and the rest recorded as deferred. One fix backfired: a per-review Shopify link pointed to the wrong page when I clicked it, so I removed it. I also set a process for copy: show me a before-and-after table, and nothing goes on the page until I approve it. Finally I had all of this written into a design standard, each rule tied to the case it came from, read before any design work. The next day it caught a word on the page that broke the standard. What I took away: an AI reviewer covers the builder's blind spots, but the decisions stay with me, and taste only transfers to someone else, or the next AI session, once it's written as rules."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why an AI reviewer instead of a person? | No designer was available, and the reviewer could read everything (source, spec, decision log) and click every state in minutes. Its role was opinions only; I made every decision, and one of its ideas was later reverted. | 没有设计师可找；AI 能在几分钟内读完源代码、需求和决定记录，点遍每个状态。它只提意见，所有决定由我做，其中一条后来还撤回了。 |
| How did you decide what to accept? | By whether it fixed something a PM would misread or a real bug, and whether it reopened a decision without new evidence. Challenges needed new evidence; only one (KPI card colors reusing area colors) had it. | 看它是否修正 PM 会误读的地方或真实 bug，以及是否在没有新证据的情况下推翻旧决定。质疑必须有新证据，只有一条（KPI 卡片借用区域颜色）有。 |
| Isn't a standards document overkill for a solo project? | Its main reader is the next AI session. Case 9 showed decisions get lost when work moves to a new chat; the standard keeps not just the decisions but why, so new pages start right. | 它最主要的读者是下一个 AI 对话。案例 9 已经说明换个对话决定就会丢；标准不只记决定，还记理由，让新页面一开始就对。 |
| What makes copy "professional" here? | Say what a thing measures in one plain sentence, in a pattern shared by sibling charts; no internal terms or pipeline facts; counts carry their unit; empty means "nothing happened", not "nothing loaded". | 用一句平实的话说明它衡量什么，同类图表用同一个句式；不出现内部术语或流程细节；数字带单位；"空"表示"没有发生"，而不是"没加载出来"。 |
| How would this work in a team? | The standard becomes the checklist for design reviews and the brief for any reviewer, human or AI; findings are ranked by severity with the rule they break, and the owner records accept, reject or defer. | 标准就是设计评审的检查清单，也是给任何评审（人或 AI）的说明；发现按严重程度排序并注明违反哪条规则，负责人记录接受、拒绝还是暂缓。 |

---

## Case 11: The model can only choose from what you show it

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Test the fixed replies first | Ask AI has 10 question types. For 5 of them (how-to, outside the data, identify a store, off-topic, praise) the right answer is a fixed reply, so they could be tested before the answer keys for the reading questions were written | 7 dev questions; the 9 test questions of these types held back |
| 2. ask-v3 | The answer prompt's one general "I can't answer that" rule split into six fixed replies. How-to: a fixed role sentence, no steps, then 1–2 pages from my approved list of 28 help pages | Haiku, 2 runs per question, 14 answers, $0.032 |
| 3. Building the how-to key turned up a bad key | For each how-to question I listed which help pages count as correct. Checking the fetched page text showed the page the golden set had for "set up the TikTok Pixel" never mentions the Pixel | Key changed before the run |
| 4. Result | The five fixed replies were exact every time. How-to: role sentence and no steps every time, but not one answer suggested only correct pages | Types 6–9: 8 of 8. How-to pages: 0 of 6 |
| 5. Reading the failures | Pixel question: it picked "share a Pixel with an ad account" and the setup page with no Pixel content, because both titles say "Pixel" or "set up". The model saw only titles and links | Picks matched title words, not content |
| 6. Two "errors" weren't the model's | Product sync: it suggested a product attributes page; I judged that page fits, so my key was too strict. "Change the default catalog location": I read it the way the model did (where the catalog lives, Shopify or TikTok Shop), not as the ads setting the question was written for, so the question was ambiguous and I reworded it | 1 key widened, 1 question reworded |
| 7. ask-v3.1: one line per page | Each of the 28 pages got one line on what it covers (shop or ads, and the task), drafted from the page headings and summaries | $0.035; every suggested page now correct |
| 8. A new failure | One of two answers to "How do merchants usually sync their catalog to TikTok Shop?" summarized merchants' sync complaints instead of declining. I ruled it wrong: reviews can be listed as related problems, but they can't answer how a process is done | How-to 5 of 6 |
| 9. ask-v3.2 | One rule added: a question about how a process works is how-to however it is worded. Each how-to question run 4 times, since the failure had come once in two | 12 of 12; $0.031; frozen |

### Where it sits in the project

```
Dashboard (done) → Ask AI: PRD → rubric → golden questions → [decline round] → answer keys → dev runs → test
                                                                  ▲ this case
```

Ask AI answers a PM's questions from the reviews. Before writing answer keys for the hard questions (reading reviews), I tested the questions whose right answer is a fixed reply. This case is about the how-to reply: the model must decline to give steps and point to the right official help page.

### 中文版

**背景（Situation）**
Ask AI 是仪表盘上的问答助手，只根据商家评论回答 PM 的问题。有 5 类问题它不该用评论回答，比如"怎么设置 Pixel"、"哪家店写的"、"夸了什么"。这几类的正确答案是固定的一句话，所以我先测它们，再去写阅读类题的答案 key。how-to 题的规定是：说一句固定的角色说明，不给步骤，再从我批准的 28 个帮助页面里推荐 1–2 个对题的。

**任务（Task）**
让模型每次都用对那句话，而且推荐的页面真的对题。

**行动（Action）**
1. **把一条笼统的"答不了"规则拆成 6 种固定回复**（ask-v3），在 7 道 dev 题上各跑 2 次，花 $0.032。
2. **定 how-to 的答案 key 时先核对页面原文：**黄金题里"设置 Pixel"对应的页面，全文一次都没提到 Pixel。所以 key 在跑之前就改了。
3. **结果：**5 种固定回复每次都一字不差（8/8）。how-to 题每次都说了角色句、没给步骤，但**推荐页面 0/6 全对**。
4. **读错的回答，而不只看分数：**
   - "设置 Pixel"选了"把 Pixel 分享给另一个广告账户"，还选了那篇根本没提 Pixel 的设置页。原因是标题里有 "Pixel" 或 "set up"。模型手里只有标题和链接，只能按标题里的词猜。
   - 另外两个"错"其实不是模型的错。"同步商品"推荐了商品属性页，我判断这页也对题，是我的 key 定得太严。"修改默认 catalog 位置"，我自己读成了"catalog 放在 Shopify 还是 TikTok Shop"，和模型一样，而不是出题时想的广告设置。说明题目有歧义，所以改了题。
5. **给每个页面加一句说明**（ask-v3.1）：写清它属于 Shop 还是广告、讲的是哪件事，共 28 句，根据页面标题和摘要起草。花 $0.035，推荐的页面全部对题。
6. **出现了新问题：**"How do merchants usually sync their catalog to TikTok Shop?"两次回答里有一次没拒绝，而是总结了商家的同步问题。我判定这是错的：评论可以作为相关问题列出来，但不能用来回答"流程怎么做"。
7. **加一条规则**（ask-v3.2）：问流程怎么做的就是 how-to，不管怎么措辞。因为上次的失败是两次里出现一次，这次每题跑 4 次：12/12 通过，花 $0.031，定稿。

**结果（Result）**
- how-to 推荐页面从 0/6 全对，到 12/12 通过代码检查；5 种固定回复始终一字不差。
- 三轮共花约 $0.10。
- 页面说明是 AI 起草的，我还没有逐句审过（未完成）。测试集的 9 道同类题要等整个提示词定稿后只跑一次，所以目前还没有测试集结果。

**收获**
- 模型只能从你给它的信息里选。只给标题，它就按标题里的词猜；告诉它每页讲什么，它就选对了。这和写工具描述（tool description）是同一个道理。
- 模型"答错"时，先查 key 和题目：这次 3 道 how-to 题里，有 1 道是 key 太严，1 道是题目有歧义。
- 一个失败只在两次里出现一次时，改完要多跑几次再下结论。

**两分钟口述版（中文）**
> "我在给评论仪表盘做一个问答助手。用户问'怎么设置 TikTok Pixel'这种操作问题时，它应该说明自己只根据评论回答，不给步骤，再从我批准的 28 个官方帮助页面里推荐一两个。第一轮测下来，固定回复每次都对，但推荐的页面 6 次没有一次全对。我去读错误的回答，发现问'设置 Pixel'时，它选了'分享 Pixel'那篇，还选了一篇根本没提 Pixel 的设置页，因为标题里有 'Pixel' 和 'set up'。原因很简单：我只给了它标题和链接，它只能按标题里的词猜。另外两个错其实不怪模型：一个是我的答案太严，另一个题目本身有歧义，我自己读的意思和模型一样。于是我给每个页面加了一句说明，写清楚它属于店铺还是广告、讲的是哪件事。之后推荐的页面全对了。又冒出一个新问题：有一次它把'商家通常怎么同步商品'当成了问评论，开始总结大家的抱怨。我加了一条规则：问流程怎么做的，不管怎么措辞都算操作问题。因为失败是两次里出现一次，这次每题跑了 4 次，12 次全部通过。三轮一共花了大约 10 美分。我最大的收获是：模型只能从你给它看的东西里做选择，这和写工具描述是同一个道理。"

### English version

**Situation**
Ask AI is the dashboard's question-answering assistant. It answers a PM's questions only from merchant reviews. For five kinds of question it shouldn't use the reviews at all, such as "How do I set up the Pixel?", "Which store wrote this?" or "What do merchants praise?". Their right answer is a fixed reply, so I tested them first, before writing answer keys for the reading questions. The how-to rule: say a fixed sentence about the assistant's role, give no steps, and suggest one or two pages from my approved list of 28 help pages.

**Task**
Get the exact reply every time, and help pages that actually fit the question.

**Action**
1. **Split one general "I can't answer that" rule into six fixed replies** (ask-v3) and ran the 7 dev questions twice each, $0.032.
2. **Checked page text while writing the how-to key:** the page the golden set had for "set up the Pixel" never mentions the Pixel, so the key was fixed before the run.
3. **Result:** the fixed replies were exact every time (8 of 8). How-to answers always had the role sentence and no steps, but **0 of 6 suggested only correct pages**.
4. **Read the failures, not just the score:**
   - For the Pixel question it picked "share a Pixel with an ad account" and the setup page with no Pixel content, because the titles say "Pixel" and "set up". It only had titles and links, so it matched title words.
   - Two "errors" weren't the model's. For product sync it suggested a product attributes page, which I judged fits, so my key was too strict. For "change the default catalog location" I read the question the way the model did (whether the catalog lives in Shopify or TikTok Shop), not as the ads setting it was written for. The question was ambiguous, so I reworded it.
5. **Gave every page one line on what it covers** (ask-v3.1): shop or ads, and which task; 28 lines drafted from the pages' headings and summaries. $0.035; every suggested page now fit.
6. **A new failure:** in one of two answers to "How do merchants usually sync their catalog to TikTok Shop?", the model summarized merchants' sync complaints instead of declining. I ruled it wrong: reviews can be listed as related problems, but they can't answer how a process is done.
7. **Added one rule** (ask-v3.2): a question about how a process works is how-to however it is worded. Because the failure had come once in two runs, I ran each how-to question four times: 12 of 12 passed, $0.031, frozen.

**Result**
- Help pages went from 0 of 6 answers fully correct to 12 of 12 passing the code checks; the five fixed replies stayed exact throughout.
- About $0.10 across three rounds.
- Not yet done: the page descriptions were drafted by AI and I haven't reviewed each line; the 9 held-out test questions of these types run once only when the whole prompt is final, so there is no test result yet.

**What I learned**
- A model can only choose from what you show it. Given titles, it matches title words; told what each page covers, it picks right. It's the same principle as writing tool descriptions.
- When the model looks wrong, check the key and the question first: of three how-to questions, one had a key that was too strict and one was ambiguous.
- When a failure shows up once in two runs, run more times after the fix before you believe it's gone.

**2-minute spoken version**
> "I'm building a question-answering assistant on top of a review dashboard. When a PM asks a how-to question, like 'how do I set up the TikTok Pixel', it should say it only answers from reviews, give no steps, and suggest one or two pages from 28 official help pages I approved. In the first round the fixed replies were right every time, but not one of six answers suggested only correct pages. I read the failures. For the Pixel question it picked a page about sharing a Pixel and a setup page that never mentions the Pixel, because the titles said 'Pixel' and 'set up'. The cause was simple: I had given it only titles and links, so it matched words in titles. Two other 'errors' weren't the model's fault: one answer key was too strict, and one question was ambiguous; I read it the same way the model did. So I added one line per page saying what it covers, shop or ads and which task, and every suggested page was correct after that. Then a new problem: once it treated 'how do merchants usually sync their catalog' as a question about reviews and summarized complaints. I added one rule: a question about how a process is done is how-to however it's worded. The failure had shown up once in two runs, so this time I ran each question four times; all twelve passed. Three rounds cost about ten cents. The main lesson: a model can only choose from what you show it, which is the same reason tool descriptions matter."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why not give the model the full help pages? | They are about 69,000 tokens, which would add cost to every answer, and the model might copy steps from them, which the how-to rule forbids. It only needs to know what each page is about, not its content. | 全部页面约 69,000 tokens，每次回答都要多花钱；而且模型可能照抄里面的步骤，违反"不给步骤"的规则。它只需要知道每页讲什么，不需要内容。 |
| Why not let it search the web for help pages? | I chose a fixed, approved list: every link can be checked, nothing off-brand or outdated can appear, and the key can be written in advance. | 我选了固定的批准列表：每个链接都能检查，不会出现不相关或过期的页面，答案 key 也能提前写好。 |
| How do you know the descriptions are right? | Each was drafted from the page's own headings and summary, and the runs show the picks now match the key. I still have to review every line; until then they're a draft. | 每句都根据页面自己的标题和摘要起草，跑分也说明现在选得对。但我还没逐句审过，在那之前它们只是草稿。 |
| Is 12 of 12 enough to call it fixed? | It's a direction, not proof: three questions, four runs each. The real check is the held-out test questions, run once when the prompt is final. | 只能说明方向，不是证明：3 道题、各 4 次。真正的检验是测试集里的同类题，提示词定稿后只跑一次。 |
| What would you do with hundreds of pages? | A list in the prompt stops working; I'd retrieve the few most relevant pages by their descriptions and give the model only those. The descriptions would still be what makes the choice possible. | 页面多了就不能全放进提示词；我会先按说明检索出最相关的几页，只把这几页给模型。说明仍然是能选对的关键。 |
| Why insist on exact sentences? | Code can check them on every run, they read the same to every user, and a decline worded freely tends to drift into a partial answer. | 代码每次都能检查；每个用户看到的都一样；措辞放开的话，拒绝常常会慢慢变成半个回答。 |

---


## Case 12: Dropping RAG: decide first whether every question needs the knowledge

### What happened (timeline)

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. The plan | Ask AI reads reviews, and reviews are often unclear about which system failed ("verification" can be TikTok Shop or the ads Business Center). To give the model product context, the plan was the standard pattern: retrieve relevant help-center passages for each question (RAG) | — |
| 2. Sources | I chose help pages from 51 candidates (Shopify Help Center, TikTok Ads Help Center, Seller University). Pages that build their text with JavaScript needed a headless browser to fetch | 27 chosen, 25 distinct pages, ~275,000 characters (~69,000 tokens) |
| 3. First search was off | Pages cut into passages and embedded locally. Searching with the question as asked returned the wrong passages for verification (enforcement policy instead of verification steps) | 223 passages of ~180 words |
| 4. Pilot: two searches compared | A = the question as asked, B = the question rewritten by Haiku into help-center words. I marked the top 5 passages of each blind | Shop round: A 44%, B 40% relevant |
| 5. The result couldn't be trusted | I don't know TikTok Shop well enough to judge Shop passages; my marks on one question's 4 enforcement-policy passages alone decided A vs B | Shop round set aside |
| 6. Ads round, then rebuilt passages | Ads is my own domain, so a second round there. The passages were too messy to judge: cut mid-sentence, an FAQ answer without its question, headings lost. Re-cut by section, each passage starting with its page and section path | 320 passages, median 139 words |
| 7. Stepping back | Even clean passages didn't fit the need. The context was meant as background every answer needs, such as which system "verification" can mean. Retrieval only finds a passage when the question shares its words: "What did merchants complain about most?" retrieves nothing useful | RAG dropped the same day |
| 8. A short background brief instead | Written from my product knowledge and the category rules, checked against the help pages, every line tagged with its source; I checked every line and corrected the Pixel row. It goes into every prompt | ~860 words, 5 sections |
| 9. Tested with vs without | 9 questions, 2 runs per version, scored blind by me; bar set before the run | 13 of 18 pairs the same; with brief better 2, without better 3; no leakage. Bar not met; brief kept by the rule set beforehand |

### Where it sits in the project

```
Dashboard (done) → Ask AI: [sources: help-center RAG → background brief] → answer rules → rubric → golden questions → …
                              ▲ this case
```

Before writing Ask AI's answer rules, I had to decide how the model gets product knowledge it can't find in reviews. This case is the decision not to use retrieval for it.

### 中文版

**背景（Situation）**
Ask AI 根据商家评论回答 PM 的问题。评论经常说不清楚是哪个系统出的问题。比如 "verification" 可能是 TikTok Shop 的商家认证，也可能是广告 Business Center 的认证。所以模型需要一些产品知识，才能读懂评论。原计划用最常见的做法：每个问题从帮助中心里检索相关段落给模型，也就是 RAG。

**任务（Task）**
找到一种给模型产品背景的方式，让它读评论时不望文生义，同时不把帮助中心的内容当成商家说的话。

**行动（Action）**
1. **选资料：**从 51 个候选页面里挑出 27 个，去重后 25 个，约 275,000 字符（约 69,000 tokens）。有些页面的文字是 JavaScript 生成的，要用无头浏览器才抓得下来。
2. **切段、做向量检索：**切成 223 段，每段约 180 词。用问题原文去检索，"认证"类问题找回来的却是"违规处罚政策"，不是认证步骤。
3. **小规模试点，比较两种检索：**A 用问题原文，B 先让 Haiku 把问题改写成帮助中心的说法。我盲评每种方法的前 5 段：A 44% 相关，B 40%。
4. **这个结果不可信：**我对 TikTok Shop 不够熟，判断不了这些段落相关不相关。光是我对一道题里 4 段"违规政策"的判断，就能决定 A 和 B 谁赢。所以这轮作废，换成我熟悉的广告领域再做一轮。
5. **广告这一轮又卡住了：**段落太乱，没法判断。有的从句子中间切开，有的 FAQ 只有答案没有问题，标题也丢了。于是按章节重新切，每段开头带上"页面 › 章节"，变成 320 段，中位数 139 词。
6. **退一步想：**就算段落干净了，RAG 也不对路。我要的是**每个问题都需要的背景**，比如"verification 可能指两个系统"。可是检索只有在问题里出现相关词时才找得到。问"商家最常抱怨什么"，什么有用的段落也检索不出来。当天就放弃了 RAG。
7. **改成一份简短的背景说明：**根据我的产品经验和分类规则写，再拿帮助页面核对，每一行都标了来源。我逐行审过，还改正了 Pixel 那一行。最终约 860 词、5 节，每次回答都带上。
8. **测试有和没有这份说明的区别：**9 道题，每种跑 2 次，我盲评，达标线在跑之前就定好。

**结果（Result）**
- 18 对回答里 13 对打平，有说明的好 2 次、没说明的好 3 次，两边都没有把说明内容当成商家说的话。
- 没达到事先定的标准，但按事先定的规则保留了说明：它是模型需要的知识，效果不明显时应该去找原因，而不是删掉。
- 可能的原因是：这 141 条问题评论里，很少出现说明要解决的那类广告混淆。等跑黄金题集时会再测一次（尚未测）。
- 整个 RAG 试点只花了几美分 API 费用，主要成本是我的时间。

**收获**
- 用 RAG 之前先问一句：这份知识是每个问题都需要，还是只有少数问题需要？每个问题都需要的，直接放进提示词；只有少数问题需要的，才去检索。
- 评判检索结果的人必须懂这个领域，否则测出来的分数没有意义。
- 先看段落本身读不读得懂，再去评检索效果。

**两分钟口述版（中文）**
> "我在给评论仪表盘做问答助手。评论经常说不清楚是哪个系统出了问题，比如 'verification' 可能是 TikTok Shop 的认证，也可能是广告账户的认证，所以模型需要产品背景。我一开始用了最标准的做法：把 25 个帮助页面切成段落，每个问题去检索相关的段落。试点时，用问题原文检索只有 44% 的段落相关，改写问题后是 40%。但我很快发现这个分数不可信：我对 TikTok Shop 不够熟，光是我对一道题的判断就能决定哪种方法赢。换到我熟悉的广告领域，又发现段落切得太乱，读都读不懂。重新按章节切好以后，我退了一步想：我要的其实是每个问题都需要的背景，比如这个词可能指两个系统。可是检索只有在问题里出现相关词时才找得到；问'商家最常抱怨什么'，它什么也检索不出来。所以我放弃了 RAG，改成一份大约 860 词的背景说明，每一行都标了来源，我逐行审过，每次回答都带上。之后做了有和没有说明的盲测，18 对里 13 对打平，没达到我定的标准。但我事先定过规则：这是模型需要的知识，效果不明显就去找原因，所以保留了。最大的收获是：用 RAG 之前，先问这份知识是不是每个问题都需要。"

### English version

**Situation**
Ask AI answers a PM's questions from merchant reviews. Reviews are often unclear about which system failed: "verification" can mean TikTok Shop's seller verification or the ads Business Center's. So the model needs some product knowledge to read reviews correctly. The plan was the standard pattern: for each question, retrieve the relevant help-center passages (RAG).

**Task**
Give the model product context so it doesn't read reviews too literally, without it passing help-center content off as something merchants said.

**Action**
1. **Sources:** I chose 27 help pages from 51 candidates, 25 after duplicates: about 275,000 characters (~69,000 tokens). Some pages build their text with JavaScript and needed a headless browser to fetch.
2. **Passages and embeddings:** 223 passages of about 180 words. Searching with the question as asked returned the enforcement policy for a verification question, not the verification steps.
3. **A small pilot comparing two searches:** A used the question as asked; B had Haiku rewrite it into help-center words first. I marked the top 5 passages of each blind: A 44% relevant, B 40%.
4. **The result couldn't be trusted:** I don't know TikTok Shop well enough to judge those passages, and my marks on one question's four enforcement-policy passages alone decided A vs B. I set that round aside and ran one on ads, my own domain.
5. **The ads round stalled too:** the passages were too messy to judge: cut mid-sentence, FAQ answers without their questions, headings lost. I re-cut them by section, each starting with "Page › Section": 320 passages, median 139 words.
6. **Stepping back:** even clean passages didn't fit the need. What I wanted was background **every** answer needs, such as "verification can mean two systems". Retrieval only finds a passage when the question shares its words; "What did merchants complain about most?" retrieves nothing useful. I dropped RAG the same day.
7. **A short background brief instead:** written from my product knowledge and the category rules, checked against the help pages, every line tagged with its source. I checked every line and corrected the Pixel row. About 860 words in 5 sections, in every prompt.
8. **Tested with vs without the brief:** 9 questions, 2 runs each, scored blind by me, with the bar set before the run.

**Result**
- 13 of 18 pairs were the same; with the brief better 2, without better 3; neither passed brief content off as merchant reports.
- The bar wasn't met, but I kept the brief under the rule I'd set beforehand: it's knowledge the model needs, so a flat result means finding out why, not deleting it.
- Likely reason: the 141 problem reviews rarely contain the ads-side confusions the brief resolves. It will be tested again on the golden question set (not yet measured).
- The whole RAG pilot cost a few cents in API calls; the main cost was my time.

**What I learned**
- Before reaching for RAG, ask whether every question needs the knowledge or only a few. If every question needs it, put it in the prompt; retrieve only what a few questions need.
- Whoever judges retrieval relevance needs domain knowledge of the source, or the score means nothing.
- Check that the passages are readable before judging retrieval.

**2-minute spoken version**
> "I'm building a question-answering assistant on top of a review dashboard. Reviews are often unclear about which system failed; 'verification' can mean TikTok Shop or the ads account. So the model needs product background. I started with the standard approach: cut 25 help pages into passages and retrieve the relevant ones for each question. In the pilot, searching with the question as asked found 44% relevant passages, and rewriting the question first found 40%. But I soon saw I couldn't trust that: I don't know TikTok Shop well enough, and my judgment on a single question decided which method won. On ads, my own domain, the passages were too messy to even read. After re-cutting them by section, I stepped back: what I needed was background that every question needs, like 'this word can mean two systems'. Retrieval only finds what a question names; ask 'what did merchants complain about most?' and it returns nothing useful. So I dropped RAG and wrote an 860-word background brief instead, every line tagged with its source and checked by me, included in every prompt. In a blind test with and without it, 13 of 18 pairs were the same, below the bar I'd set. But my rule set beforehand was that this is knowledge the model needs, so I kept it and looked for the reason. The main lesson: before using RAG, ask whether every question needs the knowledge."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| Why not put all the help pages in the prompt? | About 69,000 tokens on every answer, much of it dated or written for merchants doing setup, and the model could copy setup steps, which Ask AI must not give. The brief holds only what's needed to read reviews. | 每次回答都要多带约 69,000 tokens，内容有些过期，而且是写给正在设置的商家看的；模型还可能照抄设置步骤，而 Ask AI 规定不给步骤。背景说明只放读评论需要的那部分。 |
| Isn't dropping RAG after a small pilot hasty? | The decision didn't rest on the pilot score. It rested on what the knowledge is for: background every answer needs. Retrieval can't supply that, however good it is. | 放弃 RAG 不是因为试点分数，而是因为这份知识的用途：每个回答都需要的背景。检索做得再好也提供不了。 |
| Why keep the brief if the A/B didn't show a gain? | I set the rule before the run: it's knowledge the model needs, so a flat result means finding out why. The likely reason is that the test reviews rarely contain the confusions it resolves; it will be re-tested on the golden set. Being honest that it hasn't shown a gain yet matters more than a clean story. | 跑之前就定了规则：这是模型需要的知识，效果不明显就去找原因。可能的原因是测试评论里很少有它要解决的混淆，之后会在黄金题集上再测。诚实说明"还没看到提升"，比讲一个漂亮的故事更重要。 |
| When would you use RAG? | When only some questions need the knowledge and the source is too large for the prompt, for example hundreds of help pages for how-to questions. Even then I'd retrieve by page descriptions, not raw passages. | 只有部分问题需要、而且资料大到放不进提示词时用。比如几百个帮助页面回答操作类问题。即使那样，我也会按页面说明检索，而不是检索原始段落。 |
| How do you keep the brief from leaking into answers? | The prompt says it's background only, never something merchants said, never a cause, never setup steps; the rubric has a check for it, and the A/B found no leakage in 36 answers. | 提示词写明它只是背景，不能说成商家说的，不能当成原因，也不能当设置步骤；评分标准里有专门一项检查；A/B 的 36 个回答里没有发现泄漏。 |

---


## Case 13: Faithfulness from 73% to 93% on the test set: a judge, a prompt, a model swap that didn't help, and a Haiku checker that needed its own guards

### What happened (timeline)

Steps 1–10 on Dec 2, 2026, on the dev golden questions only; step 11, the one test run, on Dec 3.

| Step | What was done | Key numbers |
| --- | --- | --- |
| 1. Judge prompt | Wrote the AI judge (Opus 5.5) from the trimmed rubric: one answer per call, and each question type sees only its own 1–3 checks. Reason first, then Pass/Fail | 10 per-type prompts |
| 2. Calibrating the judge on 9 answers | The judge failed 4 answers on Faithful. I checked them: 2 were real (a closed account that was never closed; an invented "re-uploading"), 2 were loose labels pointing the same way, which I judged fine. Rule added: fail only when a reader would believe something the reviews don't say | Trial $0.32 + $0.19 |
| 3. Scoring all dev answers | Batch API (half price); 16 declines that were only the fixed reply not sent; 10 answers judged twice to measure the judge's own noise | 126 requests, $2.41; verdicts agreed 21/21 on re-judging |
| 4. The finding | Faithful far below target; every other headline met. Spot-checked 11 cited reviews: the judge was right each time | Faithful 76/104 (73%), target then 95% |
| 5. Prompt fix | Rule 1 got five specific sub-rules, one per error kind (no added details; keep who did what; cite a review only where it supports; country from the review; summary sentences claim nothing extra) and a reread. Its example was made up, not taken from the dev answers | 73% → 90% on the same 26 questions x 2 runs; must-mention 80% → 81% |
| 6. A different model | To test "is Haiku too weak?" with my own Gemini key: Gemini 4 Hydrogen returned 503 "high demand" for every call, so Gemini 3.8 Flash, same prompt | Faithful 83%; ~2 min per answer vs ~10 s for Haiku; same kinds of errors |
| 7. A separate check-and-fix step | A second Haiku call gets the answer plus the full text of every review it cites, and fixes only unsupported wording. Run on the same 52 drafts, so the step alone explains any change | 90% → 100% (52/52); must-mention unchanged; ~$0.001 per answer |
| 8. The checker broke rules too | Reading its changes: it recounted reviews and changed the tool's numbers (7 → 6); turned "the reviews don't show why" into "point to why" (a stated cause); flattened 11 bullets into 5 paragraphs. Fixed with a prompt line plus code guards: if a number changes, a new ID appears, or the bullet count changes, keep the draft | 3 side effects, all caught |
| 9. Target | I lowered the Faithful target to 90% on the test set, before any test run: on ~50 answers 95% and 90% can't be told apart (±8 points), and the judge can miss errors. Published demo answers still need 100% | Decided before the test run |
| 10. Full dev run | The whole pipeline (prompt v5.5 + check step + guards) on all 35 dev questions x 4 runs, judged in one batch. Reading the 2 Faithful Fails: one came from the checker itself (it changed a correct "Merchants report…" into "One merchant reports…" over three reviews), one from a sentence the checker is told to leave alone. Two more guards added after reading its edits: a number it drops, or an answer pushed over 250 words | Faithful 102/104 (98%) vs 76/104 (73%) at the start; must-mention 81% both; ~$2.2 judge |
| 11. Test run, once | Opus drafted the test keys with the dev key prompts; I spot-checked 10 and changed none. The same pipeline on all 57 test questions x 4 runs, judged by the same judge; no prompt change afterwards. I read all 12 Faithful Fails: details moved from one review to another, a meaning turned round, one review over-read three times | Faithful 168/180 (93%, 95% range 89–96%, target 90%); declines 98%; must-mention 89%; injection 12/12; ~$4.1 in all |

### Where it sits in the project

```
… → rubric v3 → AI judge → [dev scoring → Faithful 73% → prompt v5.5 → (Gemini) → check step → full dev run → test keys → one test run] → demo
                            ▲ this case
```

The judge's first full scoring showed the assistant's biggest risk: answers that sound right but say things the cited reviews don't. This case is how that was measured, fixed on the dev set, and then confirmed once on the test set.

### 中文版

**背景（Situation）**
Ask AI 根据商家评论回答 PM 的问题，每句话都要标出引用的评论 ID。"忠于评论"（Faithful）是首要指标：PM 会照着回答去做决定，一句评论没说过的话就可能误导他们。我先写了一个 AI 评分员（Opus 5.5），第一次给全部开发题打分，Faithful 只有 73%，目标是 95%。

**任务（Task）**
先确认 73% 是真问题还是评分员太严，再在不碰测试集的前提下把它提上去，同时不让回答变差（要点覆盖不能降）。

**行动（Action）**
1. **先校准评分员：**试评 9 个回答，它判了 4 个不忠实。我逐个对照原评论：2 个是真错（账户其实没关成、编了"重新上传"），2 个只是标签比原文笼统、方向没错，我认为不算错。于是给评分员加了一条标准："读者读完会不会以为评论说了它没说的事"。
2. **全部打分，用 Batch 省一半钱：**只有固定回复的拒答不送去评；10 个回答评两次，量评分员自己的波动。共 126 个请求，$2.41，重评的结论 21/21 一致。我又抽查了 11 条原评论，评分员说的都对。所以问题在回答，不在评分员。
3. **改提示词：**把错误分成几类，每类写一条具体规则（不加细节、谁做的保持原样、ID 只放在它支持的那句后面、国家只看评论本身、总结句不额外下判断），再加一句"写完对照检查"。例子是我另编的，没用开发题里的原句，避免分数虚高。结果从 73% 升到 90%，要点覆盖没降。
4. **测试"是不是模型太弱"：**用我自己的 Gemini key。强模型 Hydrogen 一直返回 503（太忙），改用 Gemini 3.8 Flash，同一份提示词：83%，每个回答要 2 分钟（Haiku 约 10 秒），错误类型也一样。换模型没有解决问题。
5. **加一个独立的核对步骤：**回答写完后，再调用一次 Haiku，只做一件事：拿着引用评论的全文逐句核对，只改对不上的地方。用同样 52 份底稿跑，这样变化只来自这一步。结果从 90% 升到 100%，要点覆盖不变，每个回答多花约 $0.001。
6. **核对者自己也越界：**我逐个看了它改过的回答，发现三处：自己重新数评论，改了工具给的数字；把"评论没说明原因"改成"评论指出了原因"；把 11 个要点改成 5 段。对策是提示词加一句，再加代码护栏：只要改了数字、加了新 ID 或要点数量变了，就丢掉修改、保留原稿。
7. **调整目标：**在跑测试集之前，我把 Faithful 目标从 95% 改成 90%。原因：50 个左右的回答，误差有 ±8 个点，95% 和 90% 分不清；评分员也会漏判。公开 Demo 的回答仍要求 100%。

**结果（Result）**
- 开发集上 Faithful 从 73% 到 90%（改提示词），再到 100%（加核对步骤），要点覆盖保持在 80–81%。
- 换成 Gemini Flash 没有帮助（83%），而且慢得多。
- 整套流程（提示词 v5.5 + 核对步骤 + 护栏）在全部 35 道开发题 × 4 次上：Faithful 102/104（98%），起点是 76/104（73%）；要点覆盖都是 81%。剩下 2 个错里，1 个是核对者自己改错的（把正确的"多位商家反映"改成"一位商家反映"），所以又加了两道护栏：删掉数字、或把回答改到 250 词以上，都保留原稿。
- 测试集（57 道题 × 4 次，只跑一次）：Faithful 168/180（93%，95% 区间 89–96%，目标 90%），拒答 98%，要点覆盖 89%，注入测试 12/12，所有目标都达到。

**收获**
- 先校准评分员，再相信它的分数。
- 规则要具体到错误类型；一句"不要编造"不够。
- 让模型"边写边查"不如单独一步"只查"。
- 让 AI 检查 AI，检查者也要被检查；能用代码确定的规则（数字、ID、结构）交给代码。
- 换模型之前先看错误类型：同一类错，换一个同档模型解决不了。

**两分钟口述版（中文）**
> "我在给评论仪表盘做问答助手，最重要的指标是回答要忠于评论。我先写了一个 AI 评分员，试评 9 个回答时，我逐个对照原评论来校准它，定下'只有让读者误会才算错'。然后用 Batch 给全部开发题打分，花了两块多美元，结果忠实率只有 73%。我抽查了 11 条原评论，评分员都对，问题在回答。我先改提示词：把错误按类型拆成五条具体规则，例子用自己编的，避免记住开发题。忠实率升到 90%。接着我想知道是不是模型太弱，用 Gemini Flash 试了同一份提示词，83%，还慢了十几倍，错误类型也一样。最后我加了一个独立的核对步骤：回答写完，再让模型拿着引用评论的全文逐句核对，只改对不上的地方。在同样 52 份底稿上，忠实率到了 100%，每个回答只多花一千分之一美元。但我看它改过的内容时发现，核对者自己也会越界：重数评论改了数字，把'没说明原因'改成了'指出了原因'。所以我加了代码护栏，数字、ID、结构一变就保留原稿。整套流程在全部开发题上是 98%，然后在测试集上只跑了一次：93%，目标是 90%（这个目标是跑测试之前定的），其他目标也都达到了。最大的收获是：让 AI 检查 AI，检查者本身也需要被检查。"

### English version

**Situation**
Ask AI answers a PM's questions from merchant reviews and cites the review IDs behind every statement. Faithfulness is the primary metric: PMs act on the answer, and one sentence the reviews don't support can mislead them. I wrote an AI judge (Opus 5.5); its first full scoring of the dev answers put Faithful at 73% against a 95% target.

**Task**
Find out whether 73% was real or a strict judge, then raise it without touching the test set and without making answers worse elsewhere (must-mention coverage must not drop).

**Action**
1. **Calibrated the judge first:** on a 9-answer trial it failed 4 answers on Faithful. I checked each against the reviews: 2 were real errors (an account "closed" that was never closed; an invented "re-uploading"), 2 were loose labels pointing the same way, which I judged fine. I added the rule: fail only when a reader would come away believing something the reviews don't say.
2. **Scored everything through the Batch API at half price:** declines that were only the fixed reply weren't sent; 10 answers were judged twice to measure the judge's own noise. 126 requests, $2.41; re-judged verdicts agreed 21 of 21. I spot-checked 11 cited reviews; the judge was right each time, so the problem was the answers.
3. **Prompt fix:** I grouped the errors by kind and wrote one specific rule per kind (no added details; keep who did what; cite a review only where it supports the claim; country only from the review; summary sentences claim nothing extra), plus a reread. The example was made up rather than taken from the dev answers, so the score wouldn't be inflated. 73% → 90%, must-mention unchanged.
4. **Tested "is the model too weak?":** with my own Gemini key. Gemini 4 Hydrogen returned 503 "high demand" on every call, so Gemini 3.8 Flash on the same prompt: 83%, about 2 minutes per answer against ~10 seconds for Haiku, and the same kinds of errors.
5. **A separate check-and-fix step:** after the answer, a second Haiku call gets the answer plus the full text of every review it cites and fixes only unsupported wording. Run on the same 52 drafts so the change comes from this step alone: 90% → 100%, must-mention unchanged, about $0.001 per answer.
6. **The checker overstepped too:** reading its changes, it had recounted reviews and changed the tool's numbers, turned "the reviews don't show why" into "the reviews point to why" (a stated cause), and flattened 11 bullets into 5 paragraphs. Fix: one prompt line plus code guards: if a number changes, a new review ID appears, or the bullet count changes, the draft is kept.
7. **Target:** before any test run, I lowered the Faithful target from 95% to 90%: on about 50 answers the range is ±8 points, so 95% and 90% can't be told apart, and the judge can miss errors. Published demo answers still need 100%.

**Result**
- Dev Faithful went from 73% to 90% with the prompt, and to 100% with the check step; must-mention coverage stayed at 80–81%.
- Gemini Flash didn't help (83%) and was far slower.
- The full pipeline (prompt v5.5 + check step + guards) on all 35 dev questions x 4 runs: Faithful 102/104 (98%), against 76/104 (73%) at the start; must-mention 81% in both. Of the 2 remaining Fails, one was introduced by the checker (it turned a correct "Merchants report…" into "One merchant reports…"), so two more guards were added: a dropped number, or an answer pushed over 250 words, keeps the draft.
- The test set (57 questions x 4, run once): Faithful 168/180 (93%, 95% range 89-96%, target 90%), declines 98%, must-mention 89%, injection tests 12/12: every target met.

**What I learned**
- Calibrate the judge before trusting its scores.
- Rules have to name the kind of error; "don't make things up" isn't enough.
- A model checking while it writes is weaker than a separate step that only checks.
- When AI checks AI, the checker needs checking too; rules code can verify exactly (numbers, IDs, structure) belong in code.
- Look at the kinds of errors before swapping models: a same-class model makes the same mistakes.

**2-minute spoken version**
> "I'm building a question-answering assistant on a review dashboard, and the key metric is that answers stay faithful to the reviews they cite. I wrote an AI judge and calibrated it on 9 answers by checking its calls against the reviews myself, settling on 'it's an error only if a reader would be misled'. Then I scored all dev answers through the Batch API for about two dollars: faithfulness was only 73%. I spot-checked 11 reviews and the judge was right, so the answers were the problem. First I fixed the prompt: five specific rules, one per kind of error, with a made-up example so the model couldn't just memorize the dev questions. That got 90%. Then I wanted to know if the model was too weak, so I tried Gemini Flash on the same prompt: 83%, over ten times slower, with the same kinds of errors. Finally I added a separate check step: after the answer is written, a second call reads the full text of every cited review and fixes only what doesn't match. On the same 52 drafts, faithfulness hit 100%, for a tenth of a cent per answer. But reading its edits, I found the checker overstepping: it recounted reviews and changed numbers, and turned 'the reviews don't show why' into a cause. So I added code guards that keep the original whenever numbers, IDs or structure change. The whole pipeline scored 98% on the full dev set, and then, run once on the held-out test set, 93% against a 90% target I had set before the run, with every other target met too. The lesson: when AI checks AI, the checker needs checking too."

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| How do you know the judge is right? | I calibrated it on a trial, checked its Fails against the reviews (11 spot checks, all right), and measured its noise by judging 10 answers twice. It can still miss errors: one re-judge caught a mislabel an earlier Pass missed, so a Pass isn't proof, and I review a sample of Passes. | 先在试评上校准，再对照原评论抽查它判的错（11 条都对），并让它把 10 个回答各评两次量波动。它仍会漏判：有一次重评抓到了上次漏掉的错，所以"通过"不等于没问题，我会抽查判为通过的回答。 |
| Isn't 100% on 52 answers too good to be true? | Yes, and it didn't hold: the full dev run gave 98%, and the test set 93% (range 89–96%). 100% meant the judge found no errors in 52 answers it had seen; the test set had new questions and keys. The drop from dev to test is the honest number to quote. | 是的，也没有保持住：全量开发题 98%，测试集 93%（区间 89–96%）。100% 只是评分员在那 52 个回答里没找到错；测试集是新题新答案。从开发到测试的下降，才是该如实讲的数字。 |
| What errors were left on the test set? | 12 of 180 answers: a detail moved from one review to another, a meaning turned round, and one review whose "this is not loading" was read as a product problem three times. They are the same kinds the checker catches on dev, so the checker reduces them but doesn't remove them; demo answers are read by a person before publishing. | 180 个回答里 12 个：把一条评论的细节安到另一条上、意思说反、有一条评论的"加载不出来"被三次读成商品问题。和开发集上核对步骤修掉的是同类错误，所以核对能减少、不能清零；Demo 回答发布前还要人读一遍。 |
| Why not just use a bigger model? | The errors were close-reading slips, and the same-class Gemini model made the same ones. A dedicated check step fixed them for about $0.001 per answer; a bigger model is 20x the price and wasn't needed. Whether Sonnet alone would reach 100% is untested. | 错误是"读得不够细"，同档的 Gemini 犯同样的错。专门的核对步骤每个回答约 $0.001 就修好了；大模型贵 20 倍，暂时不需要。Sonnet 单独能否做到没测。 |
| Isn't lowering the target moving the goalposts? | It was changed before any test run and recorded with the reasons (±8-point range on ~50 answers, judge misses); the demo answers still need 100%. Changing it after seeing the test result would be moving the goalposts. | 在跑测试集之前改的，原因写进了 PRD（约 50 个回答 ±8 个点、评分员会漏判）；Demo 仍要求 100%。看了测试成绩再改，才是挪球门。 |
| Doesn't the checker risk deleting useful content? | That's why must-mention coverage is tracked alongside: it stayed at 81%. The code guards also block structural rewrites. | 所以要同时看要点覆盖：没降，仍是 81%。代码护栏也挡住了结构性的大改。 |

---

## Diagram: how Ask AI is evaluated (dev and test)

Not a case, but a picture to draw or show when an interviewer asks "how did you evaluate the
LLM feature?". Added Dec 1, 2026. The Opus judge is designed but has not scored Ask AI answers
yet; so far the dev rounds were scored by code checks and by my own reading.

![Ask AI evaluation system: dev and test flows](images/ask-ai-eval-system.svg)

### What the diagram shows

| Part | What it is | Who makes it |
| --- | --- | --- |
| Golden questions | 87 questions across 10 question types, split into dev (33) and test (57) | Claude drafted, I edited every question |
| Rubric | For each question type: what to check, what Pass and Fail look like, and who scores it (code or the Opus judge). Shared by dev and test | Claude drafted, I edited |
| Answer key | One per question: the points a good answer must mention, with review IDs, plus exact numbers | Points drafted by Opus 5.5 and reviewed by me; numbers computed by code from the database |
| Haiku + count tool | The model being evaluated. Numbers come only from a read-only counting tool, never from the model | — |
| Scoring | Code checks (numbers, cited IDs, internal wording, length) and the Opus judge (faithful, covers the key's points) | Code; Opus 5.5 |
| Score report | Pass rate per check, against targets: headline and guardrail checks must meet target on test to publish; diagnostics show where to change the prompt next | Code |
| Human judge | Reviews keys, reads scores, decides prompt changes (dev) or publishing (test) | Me |

Rules the diagram encodes:
- Haiku never sees the key. Opus drafts keys and judges, but never answers.
- Dev: every key reviewed; the prompt changes and dev runs again.
- Test: keys only spot-checked, and only if the dev review passes the calibration bar (proposed: at least 85% of Opus's points kept unchanged and none contradicting a review); run once with the frozen prompt; results decide publishing and are never used to tune the prompt.

### 中文说明

这张图回答"你们怎么评估这个 LLM 功能"。分三块看：

- **题目和评分标准两边共用**：87 道题按 dev 33 道、test 57 道分开；rubric 按题型写好"查什么、怎样算过、由谁判"，dev 和 test 用同一套。
- **Dev 是改提示词的循环**：Opus 起草每道题的标准答案（要提到的点），我逐条审；数字由代码从数据库算。Haiku 用当前提示词答题，代码检查和 Opus 评审员对照 rubric 和 key 打分，我看报告后改提示词，再跑一轮。
- **Test 只跑一次**：提示词定稿后才跑；key 只抽查（前提是 dev 的校准达标）；分数只决定能不能发布，不拿来改提示词。

一句话：rubric 是"怎么判"，一类题一套；key 是"这道题的正确内容"，每题一份；Haiku 永远看不到 key。

### Likely follow-up questions

| Question | Answer (EN) | 回答要点（中文） |
| --- | --- | --- |
| What's the difference between the rubric and the answer key? | The rubric says how to judge a type of question, e.g. for a change-over-time question: state a rise or fall only when the rule allows it, list every month's count, match the key's numbers. The key says what is correct for one question, e.g. September 7, October 2, a fall, and the points merchants raised. You need both: the rubric without a key can't tell right from wrong content; a key without a rubric doesn't say what counts as a pass. | rubric 是一类题的评分细则（比如时间对比题：满足规则才能说升降、列出每月数字、数字要和 key 一致）；key 是一道题的标准答案（比如 9 月 7 条、10 月 2 条、下降、商家提到的几点）。两者缺一不可。 |
| Why let Opus draft the keys? Isn't that grading AI with AI? | Writing must-mention points for 87 questions by hand is the slowest step. Opus only drafts; I review every dev key, and that review is the calibration: if I keep most points unchanged and none contradicts a review, Opus can draft test keys with spot checks. Numbers never come from a model. | 87 道题的要点全靠手写太慢。Opus 只起草，我逐条审 dev 的 key，这同时是校准；达标后 test 的 key 才只抽查。数字从不来自模型。 |
| Why keep dev and test separate? | If test results were used to change the prompt, the test score would stop measuring anything new. I did this once already in the classifier: the first test set came in at 89% recall, below the 90% target, and instead of tuning on it I built a new, larger test set. | 拿 test 的分数改提示词，就等于对着考题调答案，test 分数就不可信了。分类器那部分 test 召回 89% 没到 90%，我没有对着它调，而是重建了一个更大的 test v2。 |
| Why does a human still read answers if there is a judge? | The judge is itself a model. For the summary feature its agreement with me was 84%, below the 85% bar, so I record that caveat with every judge result and read every judge fail, every trap question and a sample of passes myself. | 评审员本身也是模型。摘要那部分它和我的一致率 84%，没到 85%；所以每次结果都注明这一点，并且亲自看所有判不过的、所有陷阱题和一部分判过的。 |

---

## Appendix: How the classifier was built: the full record（分类器迭代全记录）

写于 2026 年 11 月 4 日。目的：半年后重读时，不靠记忆也能看懂分类器是怎么一步步做出来的，每个数字从哪来。上面的案例 3–6 都是从这个过程里挑出来的片段；这里是完整版本。所有数字来自项目文件，文件位置在每段末尾注明。

### A. 先读这个：名词表

| 名词 | 意思 |
| --- | --- |
| 分类器（classifier） | 读一条 Shopify 评论，回答两件事：① 有没有报告问题（第 1 层）；② 属于哪些类别（第 2 层，可以多选）。用的是 `claude-haiku-5-5` |
| 类别表（taxonomy） | 16 个问题类别，分在 3 个区域：TikTok Shop（S1–S8）、Marketing（M1–M3）、General & app setup（A1–A3、G1、G3）。最终版是 v3，文件 `docs/categories_v3.md`，里面还有 12 条归类规则 |
| Prompt | 发给模型的指令。它由类别表自动生成，所以改类别表就等于改 prompt。版本号 `classify-v1` 到 `classify-v4` |
| 示例（few-shot） | 在 prompt 里附上几条"评论 + 正确答案"给模型参考。试过两套，都没有帮助 |
| 标准答案（answer key） | 每条评论"正确"的标注，用来给模型打分。dev 集和第一个测试集由我手工标注；测试集 v2 由 Opus 起草、我审核 |
| dev 集 | 120 条评论（48 条有问题）。用来看错误、改 prompt、比较方案，可以反复用 |
| 测试集 | 留着不看、只在最后跑一次的评论，用来报告真实水平。第一个测试集 80 条（18 条有问题）；测试集 v2 201 条（88 条有问题） |
| 问题召回率（recall，主指标） | 真正有问题的评论里，模型找出了多少。漏掉的问题永远到不了 PM 手里，所以最重要 |
| 问题精确率（precision） | 模型说有问题的评论里，真的有问题的占多少 |
| 类别匹配率（category match rate） | 我和模型都说有问题的评论里，我标的每个区域，模型都至少给了一个该区域的类别（等于"该看到这条评论的团队都看到了"）的比例 |
| 类别召回率 / 精确率 | 逐个类别标签算的召回和精确，只作诊断，不是目标 |
| 95% 置信区间（CI） | 样本有限时，真实值大概率落在的范围。样本越少，范围越宽 |
| kappa | 两个标注者一致程度的指标，扣除了碰巧一致的部分。1 是完全一致 |
| 噪声（noise） | 同一个 prompt 跑两次，结果也会有几个点的波动。小于噪声的差别不能当真 |
| 重算（rescore） | 评分规则或标准答案变了之后，把所有旧实验按新规则重新打分，这样数字才能互相比较。重算不重新调用模型，不花钱 |
| 评分口径（scoring rules） | 怎样算"对"。例如"两边都标的情况，标对一个就算对" |

### B. 总览：数一数

| 项目 | 数量 | 说明 |
| --- | ---: | --- |
| Prompt 版本 | **4** | classify-v1、v2、v3、v4（最终） |
| 示例集 | **2** | 8 条示例（C3）、我挑的 4 条示例（C3a），都没有被采用 |
| 分类器跑分 | **10** | dev 集 8 次（其中 2 次是 prompt 完全不变、只为测噪声的重跑），测试集 2 次（每个测试集只跑一次） |
| Opus 标注员跑分 | **3** | 2 次校准（dev、第一个测试集），1 次为测试集 v2 起草答案 |
| 评分口径调整 | **5** | 1 次换主指标，4 次改计分规则；其中 2 次在测试集 v2 跑分之后 |
| 标准答案改动 | **34 条有记录的修改 + 1 次测试集盲标重做** | 每条修改都写了理由，`eval/label_changes.csv` |
| 费用 | 分类器约 $0.53，Opus 约 $6.56 | 分类器 10 次，按每次记录的费用相加；Opus 校准 $3.19 + 起草 $3.37 |

### C. 时间线

**10 月 15 日：先把第一个测试集藏起来**
- 抓取评论后，在做任何类别之前，先随机留出 80 条作为测试集（`eval/test_set_ids.csv`）。这些评论不参与建类别、不参与调 prompt。
- 为什么：如果测试题被用来"备课"，最后的成绩就不可信。

**11 月 2 日：定类别表 v1，手工标注 200 条**
- 用 Haiku 把差评拆成"一条一个问题"的片段，聚类，再由 Sonnet 起名字，我审核后冻结类别表 v1（19 个类别，4 个区域）。详见案例 1。
- 抽 dev 集 120 条（70 条 1–3★，50 条 4–5★），和测试集 80 条混在一起，隐藏星级，由我手工标注（`eval/label_sheet_v1.xlsx`）。
- 标注中碰到分不清的边界，就写成规则（例如认证问题看不出系统时两边都标）。详见案例 3。
- 标完后第一轮修改标签（8 条），例如"可操作性"规则：笼统的抱怨不算问题，但客服抱怨例外。

**11 月 3 日上午：C1 基线**
- `classify-v1`，Haiku，无示例。dev 当时的分数：召回 93%，精确 89%，类别标签召回 / 精确 75% / 65%。
- 文件：`eval/experiments/C1/`。

**11 月 3 日中午：审 prompt，类别表 v1 → v2 → v3，跑 C2a**
- 我逐条审了 prompt，改了一批：隐私问题例外、认证信号的写法、客服按区域分（S7 / M3 / G1）、规则编号。
- 同时合并类别：v2 把 A4 并进 G1，v3 把"App & account setup"和"General"两个区域合成一个，A5、G2 并进 G3。19 个类别 → 16 个，4 个区域 → 3 个。
- 跑 C2a（`classify-v2`）：当时召回 94%，精确 90%，类别 74% / 64%，看起来和 C1 差不多。
- **教训：** 这一轮同时改了类别、标签和 prompt，分数变了也说不清是哪个原因。从这以后：类别表和答案冻结，每轮只改一处。详见案例 4。

**11 月 3 日下午：测噪声，跑 C2b**
- 同一个 `classify-v2` 再跑两次（C2a-r2、C2a-r3）：召回在 90–94% 之间晃，精确在 90–96% 之间晃。结论：2–3 个点以内的差别是噪声。
- 发现 prompt 里规则 1（笼统抱怨要筛掉）和规则 11、A3 定义（"太复杂"要打 A3 标签）互相矛盾。对齐后跑 C2b（`classify-v3`）：召回 92%，精确 98%，A3 多标减少。详见案例 5。
- 把 2230099 改为"有问题，M2"，重算 C1 和 C2a。

**11 月 3 日下午：我审 C2b 的类别错误，改 16 条 dev 标签**
- 每条都按写好的规则给理由；规则 8 改为"catalog 看不出是哪边就标 S4 + M1"。
- 副作用：dev 标签向模型靠拢了，dev 分数会偏好看。所以真正的检验只能靠盲标的测试集。
- 同时把第一个测试集用类别表 v3 从空白表重新盲标一遍：和第一次标注相比，"有没有问题"一致 98%（kappa 0.93），类别重合 64%。这个 0.93 后来成了"我自己和自己的一致程度"的基准。
- C2c（为 3 条反复漏掉的评论放宽规则 1）考虑后没有跑：规则越复杂，越容易在别处出新错。

**11 月 3 日 15:47–16:05：C2d、C3、C3a，选定 C2d**
- C2d（`classify-v4`）：加入规则 8，删掉和认证规则冲突的旧规则 9。dev 召回 92%，精确 100%，类别 85% / 91%（当时口径）。
- C3（v4 + 8 条示例）、C3a（v4 + 我挑的 4 条示例）：示例修好了几条客服漏标，但模型会把示例的标签套到长得像的评论上，类别召回反而更低（79% / 80% vs C2d 85%）。
- **选定 C2d 为最终分类器**：不加示例，类别召回（我最看重的类别指标）最高。

**11 月 3 日 16:09：第一个测试集，只跑一次**
- 跑之前先写好规矩：测试集只看不改，不能拿它的错误回头改 prompt（`eval/experiments/C2d-test/README.md`）。
- 结果：召回 89%（16/18，置信区间 67–97%），精确 94%。我看了 12 条错误：4 条真错，8 条是两种标法都说得通。
- 跑完后把类别主指标从"类别召回率 / 精确率"换成"类别匹配率"（评分口径第 1 次调整），并定下目标：召回 ≥ 90%，精确 ≥ 80%，类别匹配率 ≥ 85%。
- 问题：召回 89% 离 90% 只差 1 点，但只有 18 条问题评论，区间宽达 30 个点，判断不了。所以要建更大的测试集。

**11 月 3 日晚：建测试集 v2，校准 Opus**
- 往前抓更早的差评（到 2024 年 11 月），把所有从没用过的有文字评论都放进测试集 v2：201 条（138 条 1–3★，其中 128 条超过 12 个月；63 条 4–5★）。
- 改规则：允许更强的模型起草标签，条件是先通过校准、再由我审核；被评估的分类器永远不能给自己出答案。
- 校准：Opus 5.5 用和分类器相同的 prompt，在我标过的 200 条上跑。"有没有问题" kappa 0.98 / 0.97，高于我自己的 0.93，通过；类别匹配率 87% / 89%，低于 90% 的及格线。
- 发现 Opus 判错的 2 条和 Haiku 判错的完全一样：两个模型的错误是相关的。
- 选混合方案：Opus 起草全部 201 条（$3.37）；我审 159 条（所有被判为没问题的差评、随机 20 条好评、所有被判为有问题的评论的类别）；其余 42 条好评沿用 Opus。详见案例 6。

**11 月 4 日上午：审表时调整两处评分口径（测试集 v2 跑分之前）**
- 第 2 次：规则 8、9 两边都标的情况（S1 + A1、S4 + M1），模型标对一个就算对。理由：看不出是哪个系统，这是评论本身决定不了的；"两边都标"是为了路由，不是模型该被扣分的地方。
- 第 3 次：A3 不计分。理由：界面复杂度可以从很多抱怨里"解读"出来，用户并没有直接说，我和模型都标不稳定。
- 两处都只改评分，不改 prompt 和标注规则；所有实验重算。

**11 月 4 日下午：审完，测试集 v2 只跑一次**
- 我审的 159 条里改了 9 条（6%）；Opus 判为没问题的 70 条一条都没改成有问题。最终 88 条问题评论。
- C2d 跑一次（$0.085）：召回 93.2%（82/88，区间 85.9–96.8%），精确 98.8%，类别匹配率 90.1%（考前口径）。
- 跑完之后又调整了两次口径：第 4 次，客服算一组（S7 + G1）；第 5 次，M3 也加进客服组。理由：不管标成哪个客服类别，都会送到客服团队。类别匹配率变成 91.4%；我采用 91.4% 作为正式成绩，同时并列写出考前口径的 90.1%。

**11 月 4 日晚：回到审核的本来目的，决定标注员**
- Claude 跑完分类器后跳过了"Opus 能不能代替我当评判"这一步，我发现后要求补做。
- 在我审过的 159 条上：kappa 0.99，类别匹配率 95%。但这是在预填答案上修改，不是盲测，会被锚定效应拉高，要和盲测校准放在一起看。
- 决定（方案 B）：以后的测试集由 Opus 独立标注，我不再审核。条件：只在校准过的 prompt 和类别表下有效，类别表一变就重新校准；用 Opus 标签算出的结果都要注明。

### D. 4 个 prompt 版本和 2 套示例

| 版本 | 实验 | 和上一版比改了什么 | 为什么改 | 结论 |
| --- | --- | --- | --- | --- |
| classify-v1 | C1 | 基线：由类别表 v1 生成，规则没编号，无示例 | 先知道起点 | — |
| classify-v2 | C2a | 一次改多处：隐私例外、认证信号、客服路由、类别表 v3、规则编号 | 我逐条审 prompt 的结果 | 和 C1 差不多，但改得太多，说不清原因 |
| classify-v3 | C2b | 只改一处：规则 11、A3、M2 和规则 1 对齐 | 规则互相矛盾，导致"既漏报又多报" | 修好最稳定的一类错误，精确率上升 |
| **classify-v4** | **C2d** | 加规则 8（catalog 看不出就两边都标），删掉旧规则 9 | 写入新定的规则，删掉冲突 | **最终版** |
| v4 + 8 条示例 | C3 | 加固定示例 | 看示例能不能修客服漏标 | 更差：模型照抄示例标签 |
| v4 + 4 条示例 | C3a | 换成我挑的 4 条示例 | 同上，少而精 | 没有超过 C2d |

Prompt 文件：`eval/experiments/<实验名>/prompt.txt`；示例：`eval/fewshot_examples_v1.json`、`v2.json`。

### E. 全部 13 次跑分，按最终口径重算后的分数

下面的数字都按最终评分口径和最终标准答案重算过，所以可以直接互相比较。当时的原始分数见时间线和 `eval/improvement_record.md`。

| 实验 | 数据集 | 模型 / prompt | 问题召回 | 问题精确 | 类别匹配率 | 类别标签 R / P |
| --- | --- | --- | ---: | ---: | ---: | --- |
| C1 | dev | Haiku / v1 | 92% (44/48) | 96% | 91% (39/43) | 81% / 90% |
| C2a | dev | Haiku / v2 | 92% (44/48) | 90% | 88% (38/43) | 86% / 96% |
| C2a-r2 | dev | Haiku / v2（重跑测噪声） | 90% (43/48) | 96% | 88% (37/42) | 82% / 97% |
| C2a-r3 | dev | Haiku / v2（重跑测噪声） | 94% (45/48) | 94% | 86% (38/44) | 82% / 96% |
| C2b | dev | Haiku / v3 | 92% (44/48) | 98% | 91% (39/43) | 86% / 96% |
| **C2d** | dev | Haiku / v4 | 92% (44/48) | 100% | 93% (40/43) | 88% / 96% |
| C3 | dev | Haiku / v4 + 8 示例 | 94% (45/48) | 98% | 89% (39/44) | 82% / 86% |
| C3a | dev | Haiku / v4 + 4 示例 | 94% (45/48) | 100% | 89% (39/44) | 83% / 94% |
| **C2d-test** | 测试集 v1 | Haiku / v4 | 89% (16/18) | 94% | 94% (15/16) | 76% / 70% |
| **C2d-test-v2** | 测试集 v2 | Haiku / v4 | **93% (82/88)** | **99%** | **91% (74/81)** | 80% / 87% |
| L1-dev | dev | Opus / v4（校准） | 98% (47/48) | 100% | 87% (40/46) | 86% / 93% |
| L1-test | 测试集 v1 | Opus / v4（校准） | 100% (18/18) | 95% | 94% (17/18) | 82% / 76% |
| L1-test-v2 | 测试集 v2 | Opus / v4（起草答案） | 100% (88/88) | 99% | 95% (83/87) | 96% / 97% |

读这张表要注意：
- dev 上各版本的召回都在 90–94% 之间，落在噪声范围里，**没有哪次 prompt 修改明显提高了召回**。进步主要在类别和精确率上。
- dev 分数偏好看：prompt 是在 dev 上调的，dev 标签也向模型靠拢过。可信的是测试集那两行。
- L1-test-v2 的分数接近满分是必然的：标准答案就是 Opus 起草、我只改了 9 条，它衡量的是"我推翻了 Opus 几次"，不是 Opus 的真实水平。

### F. 5 次评分口径调整

| # | 时间 | 改了什么 | 为什么 | 跑分前还是跑分后 | 影响 |
| --- | --- | --- | --- | --- | --- |
| 1 | 11 月 3 日 | 类别主指标：类别召回率 / 精确率 → 类别匹配率 | 逐标签的召回 / 精确看不出该做什么；我真正关心的是"该看到的团队有没有看到" | 第一个测试集跑分之后 | 新增一个主指标，旧指标保留作诊断 |
| 2 | 11 月 4 日 | 规则 8、9 两边都标（S1 + A1、S4 + M1）：标对一个就算对 | 看不出系统是评论本身的限制；"两边都标"是路由规则 | 测试集 v2 跑分之前 | C2d dev 类别匹配率 91% → 96% |
| 3 | 11 月 4 日 | A3 不计分（A3 自己的诊断行保留） | A3 常被"解读"出来，用户没直接说，人和模型都标不稳 | 测试集 v2 跑分之前 | C2d dev 96% → 93%（去掉了 A3 碰巧带来的"命中"）；第一个测试集 88% → 94% |
| 4 | 11 月 4 日 | 客服算一组：S7 + G1 | 客服只要送到客服团队就达到了目的 | 测试集 v2 跑分之后 | 类别匹配率都不变，诊断指标略升 |
| 5 | 11 月 4 日 | M3 加进客服组：S7 + M3 + G1 | 同上。代价：M3 也包含非客服的营销问题，可能碰巧算对 | 测试集 v2 跑分之后 | 测试集 v2 类别匹配率 90.1% → 91.4%，我采用 91.4% 为正式成绩 |

共同原则：只改评分，不改 prompt 和标注规则；每次都重算所有实验；前后数字都留记录。代码在 `src/score.py`（`EITHER_OR_PAIRS`、`NOT_SCORED`、`SUPPORT_GROUP`）。

### G. 标准答案是怎么变的

| 时间 | 改了什么 | 条数 | 记录 |
| --- | --- | ---: | --- |
| 11 月 2 日 | 标完后按新定的规则修改（客服补标、界面规则、可操作性规则） | 8 | `eval/label_changes.csv` |
| 11 月 3 日 | 类别表 v2 / v3 合并带来的改标、2230099 改为 M2、我审 C2b 类别错误后的修改等 | 26 | 同上 |
| 11 月 3 日 | 第一个测试集从空白表用 v3 重新盲标，取代第一次的标注 | 80 条重标 | `eval/test_relabel_comparison.md` |
| 11 月 3–4 日 | 测试集 v2：Opus 起草 201 条，我审 159 条、改 9 条 | 201 | `eval/labels_test_v2.csv`（每条有 `label_source`） |

原则：标签只因为违反了写好的规则才改，从不因为"模型的答案听起来有道理"而改；每次修改都写理由。

### H. 最终结果（写进 PRD §4）

最终分类器 C2d，在测试集 v2（201 条新评论，88 条有问题）上跑一次：

| 指标 | 目标 | 结果 | 95% 置信区间 |
| --- | --- | ---: | --- |
| 问题召回率 | ≥ 90% | **93.2%**（82/88） | 85.9–96.8% |
| 问题精确率 | ≥ 80% | **98.8%**（82/83） | 93.5–99.8% |
| 类别匹配率 | ≥ 85% | **91.4%**（74/81）；考前口径 90.1% | 83.2–95.8% |

局限：测试集 v2 的问题评论 92% 是一年以前的；"有没有问题"这一层的答案几乎都是 Opus 的，两个模型共同的错误显示不出来。已知弱点：短而笼统的抱怨和功能请求有时被筛掉（规则 1 的边界）；少数客服抱怨被漏标。

### I. 这一路学到的（对应的案例）

1. **一次只改一处**，否则分数变了也说不清原因（案例 4）。
2. **先测噪声**，再相信小差别（案例 4）。
3. **模型表现得前后矛盾时，先查 prompt 里的规则冲突**（案例 5）。
4. **示例不一定有用**：模型会照抄示例标签（C3、C3a）。
5. **dev 分数会被调参和标签漂移抬高**，只有盲标的测试集算数（案例 4）。
6. **测试集太小就判断不了目标**：18 条问题评论的区间宽 30 个点，88 条时缩到 11 个点（案例 6）。
7. **用 LLM 当标注员要校准，还要检查它和被测模型的错误是否相关**（案例 6）。
8. **评分口径也是产品决定**：衡量模型从文本里能读出来的东西，不衡量路由惯例；改口径要全部重算，看过结果才改的要说明（案例 6）。
9. **一个步骤有两个目的时，别因为拿到一个产出就忘了另一个**（案例 6）。

### English summary

The classifier (Haiku, reading only the review text) went through 4 prompt versions
(`classify-v1` to `v4`) and 2 few-shot example sets that were not adopted. It was run 10
times: 8 on the dev set (2 of them unchanged re-runs to measure noise) and once on each of two
held-out test sets. Opus 5.5 ran 3 times as a labeler: twice for calibration against the
owner's labels, once to draft test set v2's answer key. The scoring rules changed 5 times:
category match rate replaced category recall/precision as the headline; either-or credit for
"tag both" pairs; A3 not scored; and support counted once (S7 + G1, then M3), the last two
after test set v2 was scored. The answer key had 34 logged label changes plus a blind
re-label of the first test set. Final result on test set v2 (88 problem reviews): recall
93.2% (CI 85.9–96.8%), precision 98.8%, category match rate 91.4% (90.1% under the pre-run
rules). Prompt changes never measurably moved recall (90–94% on dev, within noise); fixing
the categories and conflicting rules did most of the work.
