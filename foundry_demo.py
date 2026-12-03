"""Policy retrieval with native Foundry Local inference.

Adapted from Microsoft's foundry-samples native chat completions example.
"""
import json
import sys
from urllib.request import Request as HttpRequest, urlopen


def main():
    question = " ".join(sys.argv[1:]) or "Who approves clinic supply requests?"
    request = HttpRequest(
        "http://127.0.0.1:8000/ask",
        data=json.dumps({"question": question}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=10) as response:
        result = json.load(response)

    if result["status"] == "insufficient_evidence":
        print("Insufficient evidence. Skipped model inference.")
        return
    if result["status"] != "answered":
        raise RuntimeError(f"Policy API returned {result['status']}")

    print(f"Source: {result['source_id']}", flush=True)
    print(f"Policy excerpt: {result['answer']}", flush=True)

    from foundry_local_sdk import (
        ChatSession, Configuration, FoundryLocalManager, MessageItem,
        Request, RequestOptions, SearchOptions, TextItem, TextItemType,
    )

    FoundryLocalManager.initialize(Configuration(app_name="public_health_policy_demo"))
    manager = FoundryLocalManager.instance
    model = None
    try:
        model = manager.catalog.get_model("qwen2.5-0.5b")
        if model is None:
            raise RuntimeError("The demo model is unavailable in your Foundry Local catalog.")
        if not model.is_cached:
            model.download(lambda progress: print(f"\rDownloading model: {progress:.1f}%", end="", flush=True))
            print()
        model.load()
        prompt = f"Answer using only the policy excerpt. Question: {question}\nExcerpt: {result['answer']}"
        with ChatSession(model) as session:
            session.set_options(RequestOptions(search=SearchOptions(temperature=0.0, max_output_tokens=128)))
            session.set_streaming(True)
            with Request().add_item(MessageItem.user(prompt)) as message:
                print("Assistant: ", end="", flush=True)
                with session.process_streaming_request(message) as stream:
                    for item in stream:
                        if isinstance(item, TextItem) and item.type == TextItemType.DEFAULT:
                            print(item.text, end="", flush=True)
                print()
    finally:
        if model is not None and model.is_loaded:
            model.unload()
        manager.close()


if __name__ == "__main__":
    main()
