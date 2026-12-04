# Public Health Policy Assistant

A local portfolio prototype with fictional policy excerpts. TypeScript calls a
Python FastAPI REST API, which uses token vectors and cosine similarity to
select a source. The response contains the exact excerpt and source ID.
Ambiguous or weak matches return an insufficient-evidence response.

## Run

Use Python 3.12+ and Node 24+. From this folder:

```
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app --port 8000
```

With Uvicorn still running, use a second terminal in this folder:

```
node client.ts "Who approves clinic supply requests?"
node client.ts "What is the travel reimbursement rate?"
```

The first command returns DEMO-01. The second abstains. Visit
http://127.0.0.1:8000/docs for the API interface. A stdio MCP client can launch
`python mcp_server.py` and invoke `search_demo_policy`.

## JD coverage and implementation status

| Skill | Status |
| --- | --- |
| Python, TypeScript, FastAPI, REST, JSON, MCP | Implemented locally. Verified the client-to-API request and an MCP stdio tool call. |
| Document retrieval, vector similarity, source citations | Implemented on three synthetic policy excerpts with sparse token vectors. |
| Automated evaluation, GitHub Actions | Local tests passed. Included a workflow to run them on push and pull request. |
| LLM APIs, prompt engineering, model tool selection, dense embeddings | Optional model API adapters and prompt with exact-source validation implemented. Dense embeddings and model-selected tool calls are pending. |
| Azure OpenAI, Microsoft Foundry, AWS Bedrock | Azure OpenAI and Bedrock adapters included. Live inference and a Foundry deployment are pending. |
| Copilot Studio, Power Platform, Microsoft 365 | Next milestone. Connect the policy API to a Copilot Studio action, test with a synthetic SharePoint source, then verify Teams access and permissions. |

The default implementation is extractive, and its evaluation covers source
selection and abstention. It contains no real public-health records.
Record the dates you personally work on this project. It demonstrates a
cross-language integration and does not establish years of experience.

## Resume wording after your own run and contribution

**Public Health Policy Assistant (Portfolio) | [Actual project dates]**

- Built a TypeScript client that calls Python/FastAPI endpoints to retrieve
  synthetic public-health policy excerpts with source IDs and abstention.
- Exposed policy lookup through an MCP server and added tests for source
  selection, missing evidence, and input validation. Configured GitHub Actions
  to run the evaluation suite on pushes and pull requests.

## Optional cloud and Microsoft setup

Install `requirements-cloud.txt` to enable the model adapters. Set
`POLICY_MODEL_PROVIDER=azure` and supply `AZURE_OPENAI_ENDPOINT`,
`AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`, and
`AZURE_OPENAI_DEPLOYMENT` from your authorized Azure deployment. For
Bedrock use `POLICY_MODEL_PROVIDER=bedrock`, `BEDROCK_MODEL_ID`, and
your configured AWS credentials and region. Leave the provider unset
for the local path. Never put credentials in source control.

For Power Platform, deploy the sandbox API behind an authenticated HTTPS
gateway that enforces X-API-Key (the app itself is local-only). Edit the
placeholder host in `integrations/power-platform.swagger.json` and
import the definition into a custom connector. Test AskPolicy in the
connector before adding it to a Copilot Studio agent. Add a SharePoint
library containing only synthetic sample policies as a knowledge source,
then test the agent with permitted users in Teams. Review connector and
SharePoint permissions with your tenant administrator before publishing.
The JSON was parsed locally. Import and end-to-end Microsoft tenant tests
are pending.

## Foundry Local demo

Keep the FastAPI server running with POLICY_MODEL_PROVIDER unset. In a second
PowerShell terminal running from this repository, install the optional
native SDK in your Python environment and run:

```powershell
python -m pip install foundry-local-sdk
python foundry_demo.py "Who approves clinic supply requests?"
python foundry_demo.py "What is the travel reimbursement rate?"
```

The bridge prints the source ID and exact synthetic excerpt separately from
the generated answer. It skips model inference when the policy lookup cannot
find relevant evidence. A Windows run using the original sample-based bridge
verified both outcomes. The standalone bridge packages that workflow so it
can run without modifying the upstream sample.

- [Demo evidence and screenshot locations](screenshots/README.md)
- [Microsoft native chat sample](https://github.com/microsoft-foundry/foundry-samples/tree/main/samples/python/foundry-local/native-chat-completions)
- [MIT license](LICENSE)

## Screenshots

| Cited policy lookup | Missing-evidence handling |
| --- | --- |
| ![TypeScript CLI returns DEMO-01](screenshots/typescript-cited-answer.webp) | ![TypeScript CLI abstains on an unsupported question](screenshots/insufficient-evidence.webp) |

[See the MCP tool and Windows test screenshots](screenshots/README.md).

## Evaluation and output validation

Start the local FastAPI server as described above with the model provider unset.
Run Promptfoo and DeepEval in a separate terminal from the repository root.

| Evaluation | Observed result |
| --- | --- |
| Promptfoo | 2 of 2 API regression checks passed for a correct source ID and abstention on missing evidence. |
| DeepEval with Llama 3.2 3B on Ollama | Grounded answer 1.0, unsupported negative control 0.0, threshold 0.8. |
| FastAPI output guardrail | Three mocked responses verified that the API serves the matching excerpt and withholds modified or unrelated responses. |

```powershell
npx.cmd --yes promptfoo@latest eval -c .\promptfooconfig.yaml --no-cache -o .\promptfoo-results.json
python -m pip install deepeval
ollama pull llama3.2:3b
deepeval set-ollama --model=llama3.2:3b
$env:LOCAL_MODEL_NAME = 'llama3.2:3b'
$env:OLLAMA_MODEL_NAME = 'llama3.2:3b'
$env:LOCAL_MODEL_BASE_URL = 'http://127.0.0.1:11434'
$env:OLLAMA_HOST = 'http://127.0.0.1:11434'
$env:LOCAL_MODEL_API_KEY = 'ollama'
python eval_faithfulness.py
python -m unittest -v test_prompt_guardrail
```

The API guardrail test runs in process without a live model or Uvicorn.
DeepEval scores may vary by judge and runtime. Keep the negative control
to catch unreliable scoring. The table reports observed demo results.

### Evaluation screenshots

- [Swagger response with source DEMO-01](screenshots/swagger-cited-answer.webp)
- [Swagger response when no policy matches](screenshots/swagger-insufficient-evidence.webp)
- [DeepEval negative control and pass result](screenshots/deepeval-negative-control.webp)
- [Mocked output guardrail test result](screenshots/output-guardrail-test.webp)
