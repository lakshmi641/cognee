import openai


def main() -> None:
    """
    Simple script to test whether your OpenAI API key works.
    Replace the placeholder string below with your real secret key.
    """
    client = openai.OpenAI(
        api_key="sk-proj-REPLACE_WITH_YOUR_OPENAI_API_KEY"  # set via OPENAI_API_KEY env or replace here
    )

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": "test"}],
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()

