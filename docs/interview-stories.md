# Interview stories

Cases from this project worth telling in interviews. Each case has: what happened, where it
sits in the project, a Chinese version, an English version (full STAR and a 2-minute spoken
version), and likely follow-up questions. All numbers are real project data; results that
have not been measured yet are marked as such.

| # | Case | Project stage | Skills it shows | Added |
| --- | --- | --- | --- | --- |
| 1 | When clustering didn't find the categories, product judgment did | Category list (PRD §5.4) | Embeddings, clustering, prompt iteration, taxonomy design, product judgment | Nov 2, 2026 |
| 2 | One mistranslated word, and choosing a model by the cost of its errors | Evaluation set (PRD §6) | Data quality checks, model selection, error analysis, eval hygiene | Nov 2, 2026 |
| 3 | Hand-labeling turned fuzzy boundaries into written rules | Evaluation set (PRD §6) | Labeling guidelines, domain judgment, actionability, eval hygiene | Nov 2, 2026 |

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
