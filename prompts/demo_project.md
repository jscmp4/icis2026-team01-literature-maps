# Demo project text

The project text used for the live demo and saved as `app/runs/demo.json`.

**How it was written.** Claude (model `claude-opus-5-5`, inside a Claude Code session, no
temperature setting: the model does not take one) wrote it on Sat 12 Dec 2026 from this
brief, given by the pipeline session: "an Information Systems project with about 4 distinct
aspects that different people would usually work on, 80-150 words, written the way a PhD
student or project lead would describe their own project; a realistic IS topic, not the
mock's sample project". It was written once and not tuned to make the results look good.

The intended aspects (for checking the split, not sent to the model): generative AI for
clinical documentation; algorithm aversion and automation bias; difference-in-differences
on system log data; nurses' workload and professional identity.

## Text

```text
Generative AI in hospital nursing. We study how nurses on hospital wards use a generative-AI assistant that drafts their shift handover notes from the electronic health record. Drawing on research on algorithm aversion and automation bias, we ask when nurses accept, edit or reject the drafts, and whether trust in the assistant changes with experience. We combine log data from the assistant's rollout across three hospitals with a staggered difference-in-differences design to estimate its effects on documentation time and handover errors. Interviews with nurses then explore how the assistant affects their workload and their sense of professional identity.
```

## Roles in the saved demo run

`app/runs/demo.json` was run with one submitting author and a chair, so the demo can show
conflict screening and "path to yes". Both are **illustrative picks from the run's own public
co-author network, not people connected to this project**:

- submitting author: Julia Adler-Milstein (`A5023154530`), picked because several close people
  have co-authored with her, so reviewer mode visibly drops them. In the run made with pipeline
  2026-12-12.6, the top lists show three conflicts: Kenrick Cato and Sarah Collins Rossetti
  (co-authors) and Charumathi Raghu Subramanian (same institution);
- chair: Eun-Jung Kim (`A5100462673`), picked because her co-authors reach two team members
  (Sarah Collins Rossetti via David Westfall Bates; Mikyoung Byun via Jin Yi Choi).

The team may prefer other people, or none, in a public demo: rerun with other ids
(`submitting_authors`, `chair`), or pick them live in the web app.

## Other projects used to check robustness (not saved as demo runs)

`cs_psych` crosses computer science and psychology (the team member's own story):

```text
We want to model how people form and break habits with smartphone apps. We build a reinforcement-learning model of habit formation in which actions shift from goal-directed to habitual control, and fit it to experience-sampling data where participants report their self-control, mood and craving several times a day. The aim is a just-in-time intervention that predicts moments of low self-control and nudges users away from compulsive checking.
```

`chatbot_health` is the mock's sample project, to compare with `app/fixtures/sample_run.json`:

```text
We study how AI chatbots in online mental-health communities change whether members trust peer advice, using text mining of forum posts and a field experiment with a platform partner.
```

`blockchain_coffee` is a qualitative IS project far from the AI topics above:

```text
We examine how blockchain-based traceability systems are adopted by smallholder coffee cooperatives in Colombia and Ethiopia. Using institutional theory, we ask how certification bodies, exporters and cooperatives negotiate who controls the data. The study is a multiple-case study based on interviews and field observation, and it considers what digital traceability means for farmers' bargaining power in global value chains.
```
