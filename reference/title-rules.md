# Korean Title Rules — 5 patterns

Based on an analysis of 65 articles from yozm.wishket.com (a curated Korean tech blog aggregator).

## Common criteria

| Item | Rule |
|---|---|
| Length | 15–25 chars recommended (no more than 30, hard limit 60 — matches SEO meta title limit) |
| Specificity | Numbers, tool names, metrics preferred ("3 things", "28万 DAU", "9 days") |
| Curiosity | Open with a question or reversal/negation |
| Value keyword | "method", "trick", "principle", "what I learned", "survival" — including one of these strengthens the title |
| Subtitle | A colon (`:`) is OK for adding concrete detail |
| Acronyms | OK to leave unspelled in titles even if expanded in the body (SPLADE, ID-JAG, RLS, OOM, etc.) |
| Proper nouns (English) | Never transliterate (Claude Code, LangGraph, AWS, Raspberry Pi 5 stay in English) |
| Hyphen/dash for sub-clauses | **Forbidden**. Use comma (`,`), parentheses (`( )`), or colon (`:`). Hyphens *inside* proper nouns are OK (`EfficientDet-Lite0`, `ID-JAG`). |
| Emoji | Forbidden (calm tech blog tone) |
| Question/exclamation marks | Minimal — provoke through declarative statements ("The next visitor may not be human") |
| Forbidden patterns | Abstract sentences, table-of-contents-style ("This post explains X"), flat titles with no click motivation |

❌ "AI Collaboration Diary — 9 Days I Tried to Measure Productivity But Spun Up a Server Instead"
✅ "AI Collaboration Diary, 9 Days I Tried to Measure Productivity But Spun Up a Server Instead"

---

## 5 patterns (in priority order)

### 1. Question
Form: `[subject] + why/how + [concrete content] + "?"`
Strength: Direct curiosity hook, highest click-through.
Examples:
- "AI를 잘 쓰는 기획자는 왜 질문부터 다를까?" ("Why do PMs who use AI well start with different questions?")
- "PostgreSQL의 JSONB 인덱스가 왜 일반 인덱스보다 느릴까?" ("Why is JSONB indexing slower than a regular index in PostgreSQL?")

### 2. Outcome
Form: `[number/scale] + [achievement] + "method" / "case study"`
Strength: Result reveal builds credibility, concrete numbers hook.
Examples:
- "혼자 DAU 28만 서비스를 만든 방법" ("How I built a 280K-DAU service alone")
- "AWS AI-DLC 기반 사내 배포 플랫폼 구축 사례" ("Internal deployment platform built on AWS AI-DLC")

### 3. Colon
Form: `[topic]: [concrete solution]`
Strength: High information density via topic + subtitle. Strong for technical posts.
Examples:
- "DESIGN.md: 파일 하나로 디자인 시스템을 적용하는 법" ("DESIGN.md: applying a design system from one file")
- "EfficientDet-Lite0: Raspberry Pi 5에서 실시간 객체 탐지하기" ("EfficientDet-Lite0: real-time object detection on Raspberry Pi 5")

### 4. Reversal
Form: `[negative/failure] + [alternative/lesson]`
Strength: Subverts assumptions. Strong for biz/essay categories.
Examples:
- "엉망인 코드로 시장을 이긴 Anthropic의 방식" ("How Anthropic won the market with messy code")
- "다음 방문자는 사람이 아닐 수 있다 (CX Data Trend)" ("The next visitor may not be human (CX Data Trend)")

### 5. Series
Form: `[topic] diary/lessons N`, or `[product/team] launch/build/operations log (series #)`
Strength: Suits build logs and serialized posts; builds anticipation for the next entry.
Examples:
- "두 달 꼬박 에이전트 만들며 배운 것 ③" ("What I learned building an agent for two months ③")
- "캐릭터톡 출시기 1부" ("Character Talk launch story, part 1")

---

## Recommended pattern by category

When generating 3 candidates, mix one priority pattern with two adjacent patterns for variety.

| Category | Priority | Adjacent |
|---|---|---|
| **build-log** | series / outcome | colon |
| **tech** | colon / outcome | question |
| **til** | colon | question |
| **biz** | reversal / question | outcome |
| **essay** | question / reversal | series |

---

## Candidate output format

```
[Title candidates — 5 patterns]

A (question):  {candidate A}
B (outcome):   {candidate B}
C (colon):     {candidate C}

A/B/C or your own (Enter = A):
```

Each candidate must satisfy all common criteria above (15–25 chars, no hyphen sub-clauses, no emoji, etc.).

---

## English titles

`translations.en.title` is written separately as a natural English tech blog title. The 5-pattern rule above is **not enforced** for English. Reference English engineering blog tone (Stripe Engineering, Anthropic Engineering, High Scalability).

Common English patterns:
- How we [verb] [outcome] (outcome)
- Why [subject] [unexpected behavior] (question)
- [Technique]: [concrete benefit] (colon)
