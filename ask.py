import os
import time

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)
MODEL = os.getenv("LLM_MODEL")


def ask(question, context=None):
    """Send one question to the LLM and print the answer, the tokens and the time."""
    messages = []

    if context is not None:
        messages.append({
            "role": "system",
            "content": "You are the assistant of Pulse Fitness Center. "
                       "Answer only from the gym information below. "
                       "If the answer is not there, say you don't know.\n\n"
                       + context,
        })

    messages.append({"role": "user", "content": question})

    start = time.time()
    response = client.chat.completions.create(model=MODEL, messages=messages)
    seconds = time.time() - start

    print("Answer:", response.choices[0].message.content)
    print("Tokens in:", response.usage.prompt_tokens,
          "| Tokens out:", response.usage.completion_tokens,
          "| Time:", round(seconds, 1), "seconds")
    print("-" * 60)


def main():
    question = "Is Coach Sara teaching Yoga on Thursday, and how much is the monthly membership?"

    
    print("ATTEMPT 1: ask directly")
    ask(question)

    
    print("ATTEMPT 2: give it the gym's document")
    with open("gym_info.md", encoding="utf-8") as file:
        gym_info = file.read()
    ask(question, context=gym_info)

    
    print("ATTEMPT 3: give it everything (200 documents)")
    all_documents = gym_info * 200
    ask(question, context=all_documents)

    
    print("ATTEMPT 4: ask it to book")
    booking = ("Please book me in the Yoga class with Coach Sara this Thursday at 7 PM. "
               "My name is Ahmed Hassan and my phone is 01000000000.")
    ask(booking, context=gym_info)


if __name__ == "__main__":
    main()