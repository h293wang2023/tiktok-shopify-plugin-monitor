# Interview stories

Cases from this project worth telling in interviews. Each case has: what happened, where it
sits in the project, a Chinese version, an English version (full STAR and a 2-minute spoken
version), and likely follow-up questions. All numbers are real project data; results that
have not been measured yet are marked as such.

| # | Case | Project stage | Skills it shows | Added |
| --- | --- | --- | --- | --- |
| 1 | When clustering didn't find the categories, product judgment did | Category list (PRD §5.4) | Embeddings, clustering, prompt iteration, taxonomy design, product judgment | Nov 2, 2026 |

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
| 8. Freeze | Versioned v1 list with definitions, examples and placement rules (`docs/categories_v1.md`) | 19 categories; ~$0.15 API cost for the whole phase |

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
