# Excerpt Rules

The excerpt is the preview text shown under the title on the blog index page. It activates the moment a reader decides whether to click through.

## Criteria

| Item | Rule |
|---|---|
| Length | 80–120 chars (Korean), within 2 sentences |
| Goal | **Drive click-through** — not summarize, but generate curiosity |
| Opening | Start with a problem, a question, or a surprising fact |
| Language level | No technical jargon; match the audience |
| Style | Active voice, present tense, short sentences |
| Forbidden | Copy-pasting the TL;DR; table-of-contents phrasing ("This post covers X") |

## Good examples

> 3주 만에 AI 기능 통합을 마쳤는데, 가장 힘들었던 건 기술이 아니었습니다. 그 이유를 공유합니다.

> 좋아요만으로는 충분하지 않았습니다. 사용자가 진짜 원했던 건 다른 곳에 있었습니다.

## Bad examples

❌ "이 글에서는 AI 기능 개발 과정과 배운 점, 앞으로의 계획에 대해 설명합니다."
   → Table-of-contents style; no click motivation.

❌ "AI 도입에 대한 회고입니다."
   → Too short and abstract.

---

## Generating 2 candidates

Build candidates using TITLE, KEY_MESSAGE, and the full body:

### A: problem-framing
"X was the problem / Y had to be solved"
Empathizes with readers facing similar problems.

Example: "캐릭터톡 출시 직전, 동시 접속 1만 명을 어떻게 처리할지가 막막했습니다. 결국 답은 의외의 곳에 있었습니다."

### B: result-first
"Pulled off X. The reason it was unexpectedly..."
Shows the result first to pull readers into the body for the why.

Example: "9일 만에 AI 협업 실험을 마쳤습니다. 생산성을 측정하려다 결국 서버까지 띄우게 된 과정입니다."

---

## Output format

```
[Excerpt candidates]

A: {candidate A}
B: {candidate B}

A/B or your own (Enter = A):
```

Save the chosen text as `EXCERPT`.

---

## English excerpt

`translations.en.excerpt` is written separately as a natural English excerpt. Don't translate the Korean literally — rewrite it for English-speaking readers. Aim for 80–140 characters (English).
