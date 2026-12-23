import argparse
import os

from anthropic import AnthropicFoundry
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from dotenv import load_dotenv


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Send a prompt to Claude deployed in Microsoft Foundry."
    )
    parser.add_argument("prompt", nargs="?", default="Reply with 'Foundry connection OK'.")
    args = parser.parse_args()

    resource = os.getenv("FOUNDRY_RESOURCE")
    deployment = os.getenv("CLAUDE_DEPLOYMENT")

    if not resource:
        raise SystemExit("Set FOUNDRY_RESOURCE in .env or the environment.")
    if not deployment:
        raise SystemExit("Set CLAUDE_DEPLOYMENT in .env or the environment.")

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(),
        "https://ai.azure.com/.default",
    )
    client = AnthropicFoundry(
        azure_ad_token_provider=token_provider,
        resource=resource,
    )

    message = client.messages.create(
        model=deployment,
        max_tokens=1024,
        messages=[{"role": "user", "content": args.prompt}],
    )

    print(message.content[0].text)


if __name__ == "__main__":
    main()
