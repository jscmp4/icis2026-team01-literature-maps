我的首选是 **D：把 LLM 标注选择对研究结论的影响，做成可检查、可重跑的实验**。【Medium：选题判断】你原来的 reviewing 想法确实需要扩展，但主要原因是已有产品直接覆盖了“意见→修改”的追踪，而非它太窄。

以下截至 **2026-12-11**。**High**＝读过原始论文、官方文档或产品页面；产品功能仍属官方声明，未经实测。**Medium**＝有依据的推断；**Low/unverified**＝未核实。所有缺口、差异化和工时判断均为 **Medium**，不代表证明“无人做过”。“强代表”也不等于经过统一 benchmark 的冠军。

活动官网确认了日期、评委、共享 toolkit 和 5 分钟 demo＋3 分钟 Q&A；页面没有列出评分权重。【High：[活动页](https://icis2026.aisconferences.org/events/hackathon/)】Stockholm 的前三名与你所述一致，但其限定赛题本来就包括 provenance 和 claim–evidence，因此不能据此推断所有比赛都偏爱审计工具。【High／Medium：[赛题与结果](https://ai4metascience.org/hackathon.html)】“通用 multi-agent 通常只获参与奖”未找到足够证据。【Low/unverified】

先看八个方向；每项依次是现状、未解决问题、IS 切口。

1. **Literature review**  
   强代表：[Elicit](https://support.elicit.com/en/articles/14759154-systematic-reviews-in-elicit) 已贯通检索、筛选、抽取和报告；[ResearchRabbit](https://www.researchrabbit.ai/announcement-researchrabbit-release-2025) 提供文献发现与网络探索。【High】  
   未解决：找不到交叉文献，不能证明两个研究流尚未相遇。【Medium】  
   IS 切口：对指定 AIS eLibrary／Basket-of-11 语料报告覆盖边界，并处理“同一构念不同叫法”。

2. **Problem formulation**  
   强代表：[Google AI co-scientist](https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/) 已生成、批评和迭代假设及研究方案。【High】  
   未解决：听起来新颖、重要的 RQ，不一定能被现有数据回答。【Medium】  
   IS 切口：把理论贡献、分析层级、可观测变量和 identification assumptions 放进同一张可质疑的设计表。

3. **Data collection**  
   强代表：[Qualtrics](https://www.qualtrics.com/articles/strategy-research/synthetic-data-market-research/) 已提供 synthetic panels；[AIGENIE](https://cloud.r-project.org/web/packages/AIGENIE/refman/AIGENIE.html) 已结合 LLM item generation、embeddings 和 network psychometrics。【High】  
   未解决：生成题项或合成回答，不等于取得目标人群中的 construct validity。【Medium】  
   IS 切口：检查成熟量表迁移到 GenAI、平台劳动等情境时，主体、对象、时间尺度和构念含义是否改变。

4. **Analysis**  
   强代表：[MAXQDA AI Assist](https://www.maxqda.com/products/ai-assist) 已有带解释和原文定位的 coding；[Kosmos](https://edisonscientific.com/news/announcing-kosmos) 已结合文献检索、代码分析及结果溯源。【High】  
   未解决：分析能运行、标签看似准确，仍不能保证下游推断可靠；已有研究直接展示 LLM 配置选择造成的风险。【High：[LLM Hacking](https://arxiv.org/abs/2509.08825)】  
   IS 切口：将 digital-trace 标注误差传播到回归结果，并把 mixed-methods 中的人机解释分歧保留下来。【Medium】

5. **Theorizing**  
   强代表：Ai2 于 2026-11-19 将 [Theorizer](https://allenai.org/blog/theorizer-in-asta) 加入 Asta，并开放代码；它已用文献证据生成解释及适用条件。【High】  
   未解决：生成多个合理故事，与找出能够区分它们的证据，是两回事。【Medium】  
   IS 切口：用访谈反例、过程顺序和跨案例差异检验 competing explanations，而非让 agents 投票选理论。

6. **Writing**  
   强代表：[Paperpal Agents](https://paperpal.com/blog/press-release/webinar-from-research-idea-to-first-draft-with-paperpal) 已覆盖文献比较、提纲、起草与修改，并提供 AI disclosure 功能。【High】  
   未解决：语言更顺畅，可能掩盖证据范围与贡献宣称之间的跳跃。【Medium】  
   IS 切口：追踪 abstract、findings、discussion 中的构念、因果措辞及分析层级是否一致。

7. **Reviewing**  
   强代表：[AIS AI Reviewer](https://ecis2027.uni.lu/faq-ai-reviewer/) 已进入会议流程；[Google Deep Review](https://research.google/blog/analyzing-technical-documents-with-deep-review/) 已公开；[ScholarRevision](https://scholarrevision.app/features/revision-board) 已逐条连接意见、回复与修改文本。【High】  
   未解决：修改发生，不等于意见正确、问题解决，也不能证明该意见“造成”修改。【Medium】  
   IS 切口：处理方法论不相容、相互冲突的意见，保存作者采纳或拒绝的依据。

8. **Transparency & governance**  
   强代表：[Langfuse](https://langfuse.com/docs/observability/overview) 已记录 prompts、outputs 和 tool calls；[Onus／Provenance Notebook](https://ai4metascience.org/hackathon.html) 已覆盖证据核查和研究过程记录。【High】  
   未解决：完整日志不等于读者能判断哪些研究决策受 AI 影响。【Medium】  
   IS 切口：把模型操作映射到抽样、构念操作化、编码、排除规则和最终主张，并指出需要重新检查的决定。

下面八个是**候选项目名，不是现有工具**。所有 demo 数量都是建议规模；MVP 估计假设已有可用 API、数据和基础开发环境。【Medium】

**A．Bridge Falsifier｜Literature review**  
**Pitch／why now：**“在你宣称两条文献流尚未相遇之前，主动寻找推翻它的论文。”在现有检索工具之上，把“反驳 novelty”设为明确任务。  
**5 分钟 demo：**输入两条研究流，展示候选 bridge paper、原文依据、同义词及尚未覆盖的来源；研究者判断交叉是否实质成立。  
**5–7 小时 MVP：**用现有 OpenAlex index 限定两个领域，做候选检索、少量全文核对和 coverage ledger。最近是 Elicit／ResearchRabbit；差异是可反驳的 gap claim，而非更漂亮的图。  
**最难问题：**“你怎么区别真正缺口和数据库漏收？”

**B．RQ–Evidence Contract｜Problem formulation**  
**Pitch／why now：**“把一个好听的问题变成明确的数据需求与失败条件。”假设生成已有强工具，下一步应检查研究设计是否兑现问题。  
**Demo：**输入“GenAI 是否提升员工自主性？”及数据字典，显示缺失的时间顺序、分析单位和竞争机制；现场调整 RQ 后更新设计。  
**MVP：**仅支持一种 observational panel design：结构化 RQ、数据 schema、规则检查和人工确认。最近是 AI co-scientist；差异是紧贴实际数据资产。  
**最难问题：**“这些检查凭什么判断 identification，而不是制造方法论权威感？”

**C．Construct Drift Check｜Data collection**  
**Pitch／why now：**“改写量表时，让研究者看见自己是否已经换了构念。”AIGENIE 已能生成题项，值得补上 adaptation 的概念审查。  
**Demo：**将“对组织的信任”题项改成“对 AI 的信任”，逐项展示主体、对象、维度及时间范围的改变；允许研究者反驳标记。  
**MVP：**两个构念、用户提供的原始定义和量表、逐项 diff、证据定位、人工裁决。最近是 AIGENIE；差异是追踪来源与概念迁移，不宣称完成 psychometric validation。  
**最难问题：**“你检测到的是措辞变化，还是 construct drift？”

**D．Annotation-to-Conclusion Lab｜Analysis**  
**Pitch／why now：**“同一批文本，换一个合理 prompt，你的结论还成立吗？”直接响应已有 LLM-hacking 证据。【High：[论文及代码](https://github.com/joebaumann/llmhacking)】  
**Demo：**对同一公开或明确标注的教学数据，比较不同 prompts 的标签、分组误差和回归系数；点开影响结果的原始文本，人工修正后重算。展示稳定结果也展示敏感结果。  
**MVP：**一个构念、一个模型、三个预先确定的 prompts、一种回归、少量人工参考标注。最近是上述代码及 [Boba](https://github.com/uwdata/boba)；差异是面向 IS 用户的端到端检查与报告。  
**最难问题：**“你的 specification space 是否事后选择？稳定是否只是所有 prompts 一起错？”

**E．Rival Explanation Bench｜Theorizing**  
**Pitch／why now：**“让理论解释承担被反例推翻的风险。”Theorizer 已生成解释；这个项目要求解释提出可区分的观察。  
**Demo：**针对“员工绕过 AI 建议”，比较 autonomy、mistrust、workflow mismatch；加入一段反例后，展示哪些解释需要收窄、还应问什么。  
**MVP：**三种人工确认的解释、十余段授权或教学访谈、预测—证据矩阵、反例与下一步访谈问题。最近是 Theorizer／MAXQDA；差异是持续记录解释如何因反证而改变。  
**最难问题：**“所谓反例是资料里的矛盾，还是模型误读？”

**F．Contribution Scope Check｜Writing**  
**Pitch／why now：**“从结果到 abstract，找出研究主张在哪一步变强了。”源文支持与写作功能已有产品，切口是跨章节的主张变化。  
**Demo：**追踪“某平台用户中的相关关系”如何变成“AI 改善组织绩效”，定位范围、因果和层级变化，再展示作者认可的修订。  
**MVP：**粘贴三个章节，抽取 claim tuples，做对齐与原文链接。最近是 Paperpal／Deep Review；差异是可编辑的跨章节 claim map。  
**最难问题：**“合理的理论抽象会不会被你的系统全部判成 overclaim？”

**G．Review Decision Ledger｜Reviewing**  
**Pitch／why now：**“记录为什么采纳或拒绝一条意见，以及它改变了什么研究决定。”AIS AI review 提供了明确场景，但基础 revision tracking 已有竞品。  
**Demo：**两条冲突意见、原稿和修订稿；区分措辞修改、补充证据、改变设计及有理由拒绝，展示尚未解决的冲突。  
**MVP：**一轮修改、手动导入、文本 diff、作者声明的决策理由。最近是 ScholarRevision／TypeTeX；差异是决策依据，不能把时间关联包装成因果归因。  
**最难问题：**“为什么这不只是更复杂的 response spreadsheet？”

**H．Research Decision Replay｜Governance**  
**Pitch／why now：**“证据或模型改变以后，告诉团队哪些研究决定必须重审。”已有 tracing 工具提供基础，补上研究决定之间的依赖。  
**Demo：**替换一个 coding output，系统标出受影响的主题、表格及论断；研究者确认后导出新的 decision record。  
**MVP：**只接入一个 annotation workflow，保存文件 hash、模型配置、人工决定和显式依赖图。最近是 Langfuse／Provenance Notebook；差异是变更影响检查。  
**最难问题：**“没有被记录的决定怎么办？你能证明记录完整吗？”

针对这组评委，我的排序是 **D > C > E**。【Medium：适配判断，非获奖预测】

1. **D 第一：技术闭环最清楚，也最贴你的能力。**文本标注、计算检查和研究判断都能在现场发生；非程序员队友可以制定 codebook、独立标注和质疑合理配置。Abbasi 的 human-centered analytics 与 text analysis 背景有官方依据。【High：[Notre Dame](https://mendoza.nd.edu/directory/ahmed-abbasi)】其治理价值、可复用接口也能进入另外两位评委的讨论。
2. **C 第二：最容易让不同方法背景的 IS 学者立即理解痛点。**它把“研究 rigor”落到每条题项的具体决定，工程范围较小；但必须接受“只能辅助审查”的定位。
3. **E 第三：最有理论讨论空间，也最适合现场招募非程序员。**Yoo 的研究结合 qualitative、quantitative 和 computational methods；Siau 的官方研究方向包括 human–machine collaboration。【High：[LSE](https://www.lse.ac.uk/people/youngjin-yoo)、[SMU](https://faculty.smu.edu.sg/profile/siau-keng-leng-7866)】不过，它比 D 更难在短时间内证明输出质量。【Medium】

**反对 D 的最强理由：它的方法创新已经很薄。**LLM Hacking 已有论文和代码，Boba 更早已实现 multiverse analysis。【High：见上链】如果只是加一个 dashboard，评委完全可以问“为什么不直接使用现有代码？”

因此，D 应把贡献限定为：**让 IS 研究者在不知道结果前确定合理选择，再把标注分歧追到结论和人工检查动作。**现场对照单一 prompt baseline，报告真实错误、检查负担和失败案例；不要承诺“消除 bias”。【Medium】两页 brief 最值得写的，是这个工作流究竟改变了哪项研究决定，以及它仍然无法保证什么。