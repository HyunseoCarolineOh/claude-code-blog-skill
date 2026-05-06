# Tone Library

Branch the body tone based on category, or honor a tone the user named explicitly.

- If the user mentions "D2 tone", "operations style", "Naver D2" → `tone: d2-operations`
- Otherwise → use the category guide below

---

## D2 Operations Style (`d2-operations`)

Reference: https://d2.naver.com/helloworld/6475419 — Naver Search VictoriaMetrics operations log.

Use this tone for build-log style posts that read as operational write-ups: implementation retrospectives, infra/architecture decisions, postmortems, migration stories. The voice is a calm engineering team explaining what they did and why.

### Voice and grammar (Korean)
- Formal style `~합니다 / ~습니다` consistently. No casual or spoken endings.
- First person plural: **저희(저희 팀)**. Avoid bare "나" or "우리" alone.
- Short sentences with explicit logical connectors: "그러나, 즉, 다만, 이때, 따라서, 결국, 또한, 이처럼".
- No exclamations or emoji. Calm retrospective register.

### Opening
- No callout box like "What this post covers / Key takeaway".
- Open with 1–2 natural paragraphs of background and the larger context behind the decision, then a single guidance sentence:
  > 이 글에서는 먼저 ~을 설명하고, 이어서 ~을 공유한 뒤, ~으로 마무리하겠습니다.

### Section structure
- Two-level hierarchy: H2 (`##`) → H3 (`###`).
- **Section titles are noun phrases.** No numbering ("1. ~", "2. ~").
- Recommended pattern: `Short term: explanatory noun phrase` (e.g., "Hot Tier: 랑데부 해싱을 고려한 무중단 장비 추가").

### Body conventions
- **Always state the rationale**: "~한 이유는", "~이기 때문에", "~한 점에 주의해야 합니다".
- **Expose pitfalls without sugarcoating**: "여기에 함정이 있었습니다", "단순해 보이지만 ~한 위험이 있습니다".
- **First mention of an acronym always expands it**: `RLS(Row Level Security, 행 수준 보안)`, `OOM(Out of Memory)`.
- **Use concrete numbers, not vague quantities**: "180대", "12.5억 개", "0.92바이트".
- **Bold** only on key numbers and keywords. Inline code (`` ` ``) only for commands, settings, file names, identifiers.
- Use tables aggressively for comparisons and quantitative summaries.
- Code blocks should be short and focused — config diffs, algorithm pseudocode, schema definitions.

### Closing
- The last section title is **`## 마치며`** ("Wrapping up").
- Briefly recap the result, then close with a paragraph or two of **operational insight**.
- No self-promotion. "이 경험이 ~에게 참고가 되기를 바랍니다" type endings only on outward-facing posts.

### Forbidden
- Opening callout boxes like `> **What this post covers**`
- Numbering sections (`1.`, `2.`)
- Suggestion endings like "~해보자", "~할게요"
- Metaphors, emoji, one-question-per-section devices (those belong in essay tone)

---

## Per-category guide (when not `d2-operations`)

### build-log
- **Tone**: Project diary — subject is the project/product/team. `~입니다` style.
- **Structure**: Background/constraints → what was tried → decisions and tradeoffs → results and numbers → next steps
- **Recommended**: Name companies/products/tools; use concrete numbers (duration, throughput).
- **Length**: 1500–3000 chars (Korean)

### tech
- **Tone**: Analytical and comparative. `~입니다` style.
- **Structure**: Problem/motivation → technical approach → code/config examples → results/benchmarks → lessons
- **Recommended**: Code blocks freely, diagrams encouraged.
- **Length**: 1500–3000 chars

### til (Today I Learned)
- **Tone**: Short learning notes. `~다` ending OK.
- **Structure**: What I learned today → core concept → example → applicable situations
- **Recommended**: Short and scannable, minimal code.
- **Length**: 500–1200 chars

### biz
- **Tone**: Trend or opinion piece. Mix `~입니다` and `~다`, declarative.
- **Structure**: Trend/observation → data and evidence → claim → implications
- **Recommended**: Cite market data, proper nouns, concrete cases.
- **Length**: 1200–2500 chars

### essay
- **Tone**: First-person observation. Mix `~다`/`~했다`, metaphors welcome.
- **Structure**: Question or observation → personal experience → universal insight → question to the reader
- **Recommended**: Storytelling-driven, minimal code, close with one question.
- **Length**: 1000–2000 chars

---

## All categories — common rules

- Markdown only (no raw HTML — editor uses ReactMarkdown + remarkGfm)
- Mix Korean with English technical terms naturally (don't transliterate)
- Include personal experience and concrete examples (don't read like AI)
- Hook → Body → Insight/Next steps structure
- No sensitive info (API keys, passwords, internal URLs)
- **Apply the blog glossary** if `docs/guides/blog-glossary.md` exists in the project root. Apply its three rules (full-text replacement / first-occurrence expansion / keep-as-is) to all Korean content. Ask the user how to handle terms not in the glossary, and offer to add them.
