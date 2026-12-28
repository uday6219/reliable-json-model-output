"""Command-line example for reliable structured model output."""
import os

from openai import OpenAI

from generator import ModelOutputError, generate_task


def main() -> None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("Set OPENAI_API_KEY before running this example.")

    client = OpenAI(api_key=api_key)
    user_request = input("Describe a task: ").strip()
    if not user_request:
        raise SystemExit("Please enter a task description.")

    try:
        task = generate_task(client, user_request)
    except ModelOutputError as exc:
        raise SystemExit(str(exc)) from exc

    # task is a validated TaskItem, not an untyped dictionary.
    print(task.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
