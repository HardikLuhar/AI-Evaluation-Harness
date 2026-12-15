
import json
import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from google import genai


RESULTS_FILE = "results.json"
MODEL_NAME = "gemini-3.5-flash-lite"


# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini
client = genai.Client(api_key=api_key)


# Take dataset input from the user
def get_dataset():

    dataset = []

    while True:
        try:
            total = int(input("Enter number of questions: "))

            if total <= 0:
                print("Please enter a number greater than zero.")
                continue

            break

        except ValueError:
            print("Please enter a valid whole number.")

    for i in range(total):

        print(f"\nEnter details for Question {i + 1}")

        question = input("Question: ").strip()

        while not question:
            print("Question cannot be empty.")
            question = input("Question: ").strip()

        expected = input("Expected answer: ").strip()

        while not expected:
            print("Expected answer cannot be empty.")
            expected = input("Expected answer: ").strip()

        dataset.append({
            "question": question,
            "expected": expected
        })

    return dataset


# Create prompt for Gemini
def make_prompt(question):
    prompt = (
        f"Answer only with the final answer.\n"
        f"Question: {question}"
    )

    return prompt


# Generate answer using Gemini
def ask_model(prompt):

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text.strip()


# Compare model answer with expected answer
def grade_answer(model_answer, expected_answer):

    clean_model_answer = model_answer.strip().lower()
    clean_expected_answer = expected_answer.strip().lower()

    is_correct = clean_model_answer == clean_expected_answer

    return is_correct


# Save evaluation results
def save_results(model_name, results, correct_count, total_questions, score):

    output = {
        "model": model_name,
        "run_at": datetime.now(timezone.utc).isoformat(),
        "total_questions": total_questions,
        "correct_count": correct_count,
        "score": score,
        "score_percent": round(score * 100),
        "results": results
    }

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2)


# Main evaluation function
def run_evaluation(dataset):

    correct_count = 0
    results = []

    print("\nStarting evaluation...\n")

    for item in dataset:

        question = item["question"]
        expected = item["expected"]

        prompt = make_prompt(question)

        model_answer = ask_model(prompt)

        passed = grade_answer(model_answer, expected)

        if passed:
            correct_count += 1

        result = {
            "question": question,
            "expected": expected,
            "model_answer": model_answer,
            "correct": passed
        }

        results.append(result)

        print("Question:", question)
        print("Expected:", expected)
        print("Model answered:", model_answer)
        print("Correct?", passed)
        print("-" * 40)

    total_questions = len(dataset)

    score = correct_count / total_questions

    save_results(
        MODEL_NAME,
        results,
        correct_count,
        total_questions,
        score
    )

    print("\nEvaluation completed!")
    print("Total questions:", total_questions)
    print("Correct answers:", correct_count)
    print("Final score:", score)
    print(f"Final score percent: {score * 100:.0f}%")
    print(f"Saved results to {RESULTS_FILE}")


# Program entry point
if __name__ == "__main__":

    dataset = get_dataset()

    run_evaluation(dataset)
