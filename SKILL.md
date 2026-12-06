---
name: llm-token-optimizer
description: >-
  Comprehensive guide and operational runbook for optimizing LLM token consumption, latency, and cost
  while maximizing model productivity and reasoning quality. Use when designing prompts,
  implementing RAG/agent workflows, integrating semantic caching, configuring structured outputs,
  or routing tasks across model tiers.
---

# LLM Token & Efficiency Optimizer (SKILL.md)

This skill provides an enterprise-grade architecture and standardized operational procedures to minimize LLM token consumption, reduce API costs, and accelerate inference throughput while systematically mitigating the inherent limitations of isolated optimization techniques.

---

## 1. 4-Layer Optimization Pipeline

Every incoming user or system prompt request passes sequentially through four optimization checkpoints:

```text
[User / System Request]
          │
          ▼
┌─────────────────────────┐
│ Layer 1: Semantic Cache │ ─── (Hit: Similarity >= Threshold & Valid TTL) ───► Instant Return (0 Tokens)
└─────────────────────────┘
          │ (Miss)
          ▼
┌─────────────────────────┐
│ Layer 2: Model Routing  │ ─── Evaluate task complexity and risk profile
└─────────────────────────┘
          │
          ├── Routine / Standard ────► Route to Fast Tier (Flash / Mini / 8B)
          └── Complex / Reasoning ───► Route to Strong Tier (Pro / Sonnet / 70B)
          │
          ▼
┌─────────────────────────┐
│ Layer 3: Context & Comp │ ─── Compress RAG documents, extract salient entities,
└─────────────────────────┘     strip boilerplate, markup, and low-information tokens
          │
          ▼
┌─────────────────────────┐
│ Layer 4: Structured Out │ ─── Enforce strict JSON Schema / grammars; eliminate conversational fluff
└─────────────────────────┘
          │
          ▼
[High-Quality Minimal-Token Output]
```

---

## 2. Core Trade-offs & Limitation Mitigations

| Strategy | Primary Benefit | Inherent Limitation | Systematic Mitigation in this Skill |
| :--- | :--- | :--- | :--- |
| **Prompt Compression** *(LLMLingua)* | Reduces input context tokens by 50% - 80%; expands effective context capacity. | Risk of pruning critical numbers, code snippets, legal entities, or negation logic. | **Preservation Masking:** Pin and protect critical entities (named entities, digits, equations, conditional operators `NOT`, `ONLY`, `BEFORE`) prior to compression. Only compress decorative background prose. |
| **Semantic Caching** *(GPTCache)* | 100% token savings on repeated or semantically equivalent queries; response latency < 20ms. | Serving stale data, or false positive cache hits on questions containing subtle negation words. | **Strict Polarity Filtering + Dynamic TTL:** Enforce polarity checks (detecting words like `not`, `without`, `except`) before confirming a cache hit. Attach TTLs keyed to underlying data volatility. |
| **Structured Output** *(Outlines/Guidance)* | Eliminates token waste on markdown chatter and conversational filler; ensures 0 parse retries. | Risk of infinite generation loops when schema constraints contradict model reasoning capabilities. | **Graceful Timeout & Schema Fallback:** Configure explicit `max_tokens`; keep schemas as simple as possible; provide automatic fallback to raw text parsing on timeout. |
| **Intelligent Routing** *(RouteLLM/LiteLLM)* | Slashes API costs by delegating simple tasks to low-cost models (benchmark-dependent). | Router misclassifications can send complex prompts to weak models, degrading output quality. | **Dual-Threshold & Escalation Policy:** Ambiguity-zone queries (score `0.4–0.6`, where router confidence is near random) escalate to the stronger model, and low-confidence small-model outputs escalate automatically. |

---

## 3. Token-Saving Prompt Engineering Rules

When constructing prompts or designing agent instruction files, strictly enforce the following rules:

1. **Eliminate Politeness and Conversational Fluff:**
   * ❌ *Avoid:* "Please be so kind as to read through the following text carefully and if possible let me know..."
   * ✅ *Use:* "Task: Extract security vulnerabilities from the code below. Format: concise bullet points."

2. **Use Concise Delimiters and Markdown:**
   * Use triple backticks (```) or compact XML tags (`<ctx>`, `<req>`) rather than verbose prose transitions.

3. **Enforce Zero-Chatter Output:**
   * Always append explicit output formatting directives:
     `Return raw JSON only. No markdown formatting, no explanations, no prefix/suffix.`

4. **Minimal Few-Shot Examples:**
   * Rather than 5 lengthy examples, provide 1–2 ultra-concise edge-case examples that illustrate the exact boundary constraints.

### 3.1 Multi-Agent Budget & Heartbeat Circuit Breakers
When orchestrating multiple parallel agents or recurring autonomous loops (distilled from `paperclipai/paperclip` governance):
1. **80% Warn / 100% Hard Budget Cap:** Emit an alert at **80%** utilization (early runway to wrap up in-flight work) and hard-pause non-critical loops at **100%** to prevent runaway spend.
2. **Atomic Task Locking:** Assign a single owner/lock per task or worktree so parallel subagents never burn duplicate tokens solving the same ticket.
3. **External Egress Approval Gate:** Require explicit human sign-off before autonomous agents execute state-mutating external calls (public publishing, paid API batch renders, external repo writes).

### 3.2 System-One / Two-Tier Structured Audit Routing
For high-volume batch classification, QA auditing, SEO/content grading, or log triage (100–10,000+ items), never feed every item directly to a frontier reasoning model:
1. **Tier 2 (Frontier Architect):** Author the strict typed evaluation rubric (binary pass/fail, multiple-choice enum, or bounding-box schema) and edge-case examples.
2. **Tier 1 (System-One Structured Evaluator):** Batch-scan all items using an ultra-low-cost structured decision model (e.g., a Flash-tier constrained-JSON model via OpenRouter — check current provider pricing) returning calibrated choices and confidence scores.
3. **Flagged-Only Escalation:** Route **only** flagged errors or low-confidence items back to the frontier model for deep inspection and repair—cutting batch audit costs by 10x–50x without sacrificing quality.

### 3.3 Ultra-Terse Output & Recoverable Tool-Output Compression
Inspired by `JuliusBrussee/caveman`:
1. **Tool-Output Truncation with Pointer:** Never dump raw 10KB+ CLI logs, stack traces, or JSON blobs into context; summarize to key error lines/counts and retain a file path pointer for on-demand recovery.
2. **Terse Delta Reporting:** During iterative coding loops, emit concise bullet diffs (file, symbol, result) instead of multi-paragraph recaps; expand full prose only when the user asks for an explanation.
3. **Zero Loss of Exact Identifiers:** Compression must never alter file paths, error codes, numeric thresholds, or CLI flags.

---

## 4. Dependencies & Production Helpers

- **Optional Libraries:** `pip install llmlingua gptcache litellm outlines` (choose only what the host project uses).
- **Helper Script:** See `scripts/token_helpers.py` (`compress_context_safely` and `route_model`, where `> 8000` chars ≈ 2K+ tokens triggers `pro-tier` to prevent attention degradation).
- **Git Policy:** See `references/shared/git-policy.md` when committing changes.

## Common Rationalizations

| Excuse | Rebuttal |
| :--- | :--- |
| "Send the full 20KB log; context is cheap." | Raw log dumps bloat context and degrade attention. Truncate with a file-path pointer. |
| "Always use the flagship model to be safe." | Simple extraction/classification belongs on Flash-tier with escalation on ambiguity. |
| "Skip polarity checks on semantic cache." | `not`/`without`/`except` invert intent and cause silent false-positive cache hits. |

## Red Flags

- Dumping 10KB+ raw CLI logs or JSON blobs into context without pointers.
- Routing trivial classification/formatting to flagship reasoning models.
- Missing `max_output_tokens` bounds on structured output calls.

## Verification

- [ ] Cache polarity and TTL verified (if semantic caching is enabled).
- [ ] Task routed to appropriate tier; ambiguity (`0.4–0.6`) and `> 8000` char prompts escalated.
- [ ] Output uses zero-chatter / JSON schema directives where applicable and `max_output_tokens` is set.
- [ ] Run `python scripts/token_helpers.py` (or unit tests) to confirm helper syntax if used.
