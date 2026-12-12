# Round 2：独立意见

## 1. 对 coordinator 分析的批评

**新事实里最重要的一条，coordinator 没有用足。** 你自己的数据显示：
- 最重要的替代解释，人和 AI 都提到了。
- 后来撑起修改稿 Discussion 的那个机制，只有两位人类提到。
- 只有 AI 指出了文字重复。

这说明审稿中价值最高的贡献是**生成性**的，而且只来自人类。人和 AI 的收敛反而是好事，说明信度高。这削弱了"同质化是核心问题"的论点：要的不是一般意义上的多样性，而是能产出新东西的多样性。

**A（lens map）有三个硬伤。**
1. **没有结果变量。** 它只描述 review 讲了什么，不显示 review 做成了什么。Abbasi 一定会问"哪个决策因此改变"。AE 本来就读完了所有 review，自己知道每份的角度，事后画一张 lens 图对他增益很小。真正需要 lens 信息的时间点是分配 reviewer 之前，那时还没有 review 可以拿来画图。
2. **概念混淆。** AIS 的五个维度描述的是论文的贡献类型，不是 reviewer 的 lens。一份 review"谈了方法"，不等于这位 reviewer 持方法论视角。你观察到的三种 lens（稳健性、框架/理论、综合排序）更像角色分工，和五维对不上。
3. **ground truth 有循环。** 你的手工表记录的是"谁提了什么"，不是 lens 标签。而且表是你自己建的，又由你来评估工具，评委一眼能看穿。

**"A + B 的 reviewer 推荐"范围过大。** 这等于三个产品：lens map、OpenAlex 推荐、lens card。5–7 小时做不完。reviewer 推荐已有 TPMS、Elsevier 的 reviewer 推荐工具（我较有把握存在）。从论文推断出来的 lens 也不等于审稿时的 lens。用真实学者建档，会把治理风险直接递给 Siau。

**Meta-Science hackathon 的启示被低估了。** 前两名都靠三样东西：机器提议、确定性校验、植入错误后报告自己的 recall/precision。A 缺少这种"自证可靠"的评估。另外，Onus 已经做了 claim–evidence 核查，所以 C 的新意基本没了。

还要注意，那次是盲评、按 5 项打分；ICIS 不是盲评，也没有公开 rubric。可以借鉴的是"可靠性证据"这种形式，评分权重不能直接照搬。

## 2. 对另一模型的评价

**比 coordinator 强的地方：**
- 每个方向都锚定一个具体的 AE 或 reviewer 决策。
- 引用的 MISQ AE 指南（不靠数票）和 ISR editorial（别把立场分歧包装成"理论贡献不足"）是 IS 评委认的依据。
- ② Disagreement Map 比 lens map 好：它回答的是"这个冲突来自事实、标准还是立场"，这是 AE 真实要做的判断。
- ④ Lens Lab 的评估设计很巧：切换 lens 时，事实判断不应漂移。这是一个可检验的不变性。
- 它坦白"六份 review 只是一个案例，不是六个样本"，比 coordinator 诚实。

**比 coordinator 弱的地方：**
- 它押注的 Revision Receipts 和我第一轮的选择一样，都是 Onus 模式的变体。它没有回应你对新意的担忧，只是劝你接受"窄而可靠"。
- ① 核查 reviewer 的事实断言，作者会喜欢，但编辑会觉得这是在对付 reviewer，在这个场合不讨好。

## 3. 最终建议（我修改了第一轮的选择）

第一轮我押的是修改核验账本，互补图只放在第二屏。你的数据让我把两者倒过来：**核验账本降为测量工具，人机互补变成主论点。**

**Review Impact Trace：** 把每条意见（人类的和 AI 的）追踪到它在修改稿中真正引起的变化，用"后果"而不是"提及次数"来比较人与 AI 审稿的贡献。

- **新论点：** 已有研究比较的是意见的重叠度，比如 Liang et al. 2024（较有把握存在）。这里按修改后果加权：哪些重要修改是 AI 本可以预先提出的，哪些只有人类会提出。ECIS 2027 让 AE "weigh the AI feedback less heavily"，这个工具回答的正是"在哪些方面少信"。人类审稿精力应该投到 AI 预见不到的地方。
- **管线：**
  1. 原子意见切分。
  2. 用 response letter 和 v1/v2 diff 把修改归因到意见。
  3. 证据引用必须能用字符串匹配到原文。
  4. 对每处修改判断：AI 是否提过、是否预见到了。
- **评估：**
  - 植入错误，报告归因的 recall/precision（Onus 式）。
  - 一位 AE 队友盲判每处修改的重要性。
  - 从 OpenReview 取 3–5 篇 ICLR 论文：用固定 rubric 生成 AI review，再看它能预见多少由人类意见触发的修改。
- **保底：** 比较层做不完，追踪引擎本身就是一个能用的 R&R checker，可以按第一轮方案交付。

**最强反对理由：**
- **权威性混淆。** 作者会认真回应有约束力的人类意见，AI 的发展性意见本来就更少被采纳。所以"预见度"必须和"采纳度"分开算。
- **"重要性"是主观的。** 一句话的机制，可能比两页稳健性分析更重要，所以必须由人来判断，不能只看 diff 大小。
- **n 极小。**
- **叙事迎合听众。** "AI 抓不到人类最有价值的东西"正是满屋审稿人想听的，评委反而可能更挑剔，所以证据必须过硬。
- **注意措辞。** 要定位为帮 AIS 服务找到合适的位置，而不是在 AIS 主场审计 AIS。

## 4. 45 秒招募 pitch

> This year one of my papers got five human reviews and one AI review from the AIS pilot. The same main alternative explanation came up again and again, the AI included. But the idea that rebuilt my Discussion came from just two humans, the AE and one reviewer. The AI never named it.
>
> ECIS 2027 now makes AI review the default and tells AEs to "weigh the AI feedback less heavily." Less heavily on what? Nobody can say yet.
>
> We'll build a tool that traces every review comment, human or AI, to what it actually changed in the revised paper, with clickable evidence, and shows which consequential changes only humans saw coming. I'll handle the code. I'm looking for an AE or editor to define what makes a comment consequential, and to judge whether our tool gets it right. If you've ever wondered what your reviews actually did, come build this with me.
