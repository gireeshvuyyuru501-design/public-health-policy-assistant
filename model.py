"""Optional model adapters. Only synthetic text belongs in this demo."""
import os


def generate(provider: str, question: str, excerpt: str) -> str:
    system = (
        "You answer questions about fictional policies. "
        "Quote the supplied excerpt verbatim if relevant, or reply ABSTAIN."
    )
    message = f"Question: {question}\nExcerpt: {excerpt}"
    if provider == "azure":
        from openai import AzureOpenAI

        client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.environ["AZURE_OPENAI_API_VERSION"],
            timeout=8,
            max_retries=0,
        )
        result = client.chat.completions.create(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            messages=[{"role": "system", "content": system}, {"role": "user", "content": message}],
        )
        return result.choices[0].message.content or ""
    if provider == "bedrock":
        import boto3
        from botocore.config import Config

        client = boto3.client("bedrock-runtime", config=Config(
            connect_timeout=3, read_timeout=8, retries={"total_max_attempts": 1}
        ))
        result = client.converse(
            modelId=os.environ["BEDROCK_MODEL_ID"],
            system=[{"text": system}],
            messages=[{"role": "user", "content": [{"text": message}]}],
        )
        return "".join(part.get("text", "") for part in result["output"]["message"]["content"])
    raise ValueError("Unknown model provider")
