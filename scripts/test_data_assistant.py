
from scripts.data_assistant import ask_data_assistant

questions = [
    "Which payer has the highest denial rate?",
    "What are the top denial reasons?",
    "How many claims are pending?",
    "Which facilities have the highest outstanding AR?",
    "Give me an overall claims summary."
]

for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("=" * 60)

    answer, data = ask_data_assistant(question)

    print("\nAI ANSWER:")
    print(answer)

    if data is not None:
        print("\nDATABASE RESULTS:")
        print(data.to_string(index=False))
