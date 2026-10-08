# TypeSafe AI SDK - Structured LLM Evaluations

**Status**: Verified working (2026-10-08)
**Package**: `@typesafe-ai/sdk` (npm)
**Gateway**: `https://gateway.smith.langchain.com`
**Auth**: `LANGSMITH_API_KEY` in `/root/.profile`

## Quick Start

```bash
# Already installed
npm list @typesafe-ai/sdk

# Test
export LANGSMITH_API_KEY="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"
node /root/typesafe_test.mjs
```

## Usage Pattern

```typescript
import { noul, num, bool, enum, TypeSafeClient } from "@typesafe-ai/sdk";

const client = new TypeSafeClient({
  apiKey: process.env.LANGSMITH_API_KEY,
  baseURL: "https://gateway.smith.langchain.com",
});

const result = await client.systemOne({
  state: "Your prompt/context here",
  model: "semif-qwen3.5-4b",  // or semif-llama-3.1-8b, semif-qwen3-32b
  questions: {
    is_helpful: noul("Does this answer the question?"),
    quality: num("Rate 1-10"),
    accurate: bool("Factually correct?"),
    category: enum("Type?", ["code", "docs", "chat", "other"])
  }
});

// result.answers = {
//   is_helpful: { noul: 0.85, type: "noul" },
//   quality: { num: 8, type: "num" },
//   accurate: { bool: true, type: "bool" },
//   category: { enum: "code", type: "enum" }
// }
```

## Available Models (LangSmith Gateway)

| Model | Best For |
|-------|----------|
| `semif-qwen3.5-4b` | Fast eval, general purpose |
| `semif-llama-3.1-8b` | Balanced quality/speed |
| `semif-qwen3-32b` | Complex reasoning tasks |

## Question Types

| Type | Import | Returns | Use Case |
|------|--------|---------|----------|
| `noul` | `@typesafe-ai/sdk` | `{noul: 0-1, type: "noul"}` | Confidence scoring |
| `num` | | `{num: number, type: "num"}` | Ratings, counts |
| `bool` | | `{bool: boolean, type: "bool"}` | Yes/no checks |
| `enum` | | `{enum: string, type: "enum"}` | Classification |
| `str` | | `{str: string, type: "str"}` | Short text extraction |

## Why Use This?

**Problem**: Free-text LLM outputs are unreliable for automation.
**Solution**: Constrained, typed outputs you can program against.

```typescript
// Instead of parsing "I'd rate this 7/10, it's mostly accurate"
if (result.answers.quality.num < 7) process.exit(1);  // CI gate
while (!result.answers.accurate.bool) await retry();  // Auto-retry
```

## Verified Test

```bash
$ node /root/typesafe_test.mjs
Response: {
  "answers": {
    "is_helpful": { "noul": 0.269, "type": "noul" }
  },
  "model": "semif-qwen3.5-4b",
  "usage": { "input_tokens": null, "output_tokens": null }
}
```

## Integration Ideas

- **PR review bot**: Auto-score code quality
- **Doc freshness check**: `noul("Is this documentation current?")`
- **Test generation**: `enum("What test type?", ["unit", "integration", "e2e"])`
- **Hallucination detector**: `bool("Any made-up facts?")`

## Notes

- No OpenCode native integration (not a provider) - use as SDK in scripts
- LangSmith gateway handles model routing, no per-provider keys needed
- `noul` = "Not Obviously Unhelpful Language" - calibrated confidence score
- Token usage not always returned by gateway