import ollama

MODEL = 'qwen3:1.7b'

def ask_llm(prompt : str):
    response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role":"user",
                    "content": prompt
                }
            ],
            options={
                "num_ctx": 2048
            }
        )
    return response.message.content;


print(__name__)
if __name__ == "__main__":

    print("Agent 001 - Local LLM Test")

    while True: 

        user_input = input("\n You: ")

        if user_input.lower() == "exit":
            break

        answer = ask_llm(user_input)

        print("\nAI:", answer);