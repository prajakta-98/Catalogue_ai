from app.llm import ask_assistant

question = "Show me all available products."

response = ask_assistant(question)

print("\nUser Question:")
print(question)

print("\nAI Assistant Response:")
print(response)