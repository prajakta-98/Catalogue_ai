from app.llm import ask_assistant


def main() -> None:
    print("AI Product Catalogue Assistant")
    print("Ask about products, or type 'exit' to quit.")

    while True:
        try:
            question = input("You: ").strip()
        except EOFError:
            print("\nGoodbye!")
            break

        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not question:
            continue

        answer = ask_assistant(question)
        print(f"Assistant: {answer}\n")


if __name__ == "__main__":
    main()
