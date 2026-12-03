# Demo screenshots

| Screenshot | What it shows |
| --- | --- |
| [TypeScript cited answer](typescript-cited-answer.webp) | A successful FastAPI lookup with source ID DEMO-01. |
| [Insufficient evidence](insufficient-evidence.webp) | The client returns a null source ID for an unsupported question. |
| [MCP tool pass](mcp-tool-pass.webp) | The local MCP tool returns DEMO-01. |
| [Local test run](local-tests.webp) | The original three backend tests pass on Windows. The current suite has four tests. |

## Foundry Local console excerpt

The reported Windows run returned the supervisor-approval answer for DEMO-01
and skipped inference for the unsupported question.

```text
Source: DEMO-01
Model loaded and ready.
Assistant: Clinic supply requests must be approved by a supervisor before they can be submitted.
Model unloaded.
Insufficient evidence. Skipped model inference.
```
