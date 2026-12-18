import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

MODEL = "gemini-3.5-flash-lite"
MAX_ITERATIONS = 20


def main():
    parser = argparse.ArgumentParser(description="AI agent")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()  # exits with code 2 if no prompt is given

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set (add it to .env)")

    client = genai.Client(api_key=api_key)
    messages = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)]),
    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    for _ in range(MAX_ITERATIONS):
        response = client.models.generate_content(
            model=MODEL,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[available_functions],
                temperature=0,
            ),
        )

        usage = response.usage_metadata
        if args.verbose and usage is not None:
            print(f"Prompt tokens: {usage.prompt_token_count}")
            print(f"Response tokens: {usage.candidates_token_count}")

        # The assistant's turn: keep it in the history so the model remembers
        # what it asked for (including any function calls).
        for candidate in response.candidates or []:
            if candidate.content:
                messages.append(candidate.content)

        if not response.function_calls:
            print("Final response:")
            print(response.text)
            return

        # Run each requested function and send all results back as one turn.
        function_responses = []
        for function_call in response.function_calls:
            result_message = call_function(function_call, verbose=args.verbose)
            parts = result_message.parts or []
            function_response = parts[0].function_response if parts else None
            if function_response is None or not function_response.response:
                raise RuntimeError("Function call returned an empty result")
            if args.verbose:
                payload = function_response.response
                print(f"-> {payload.get('result', payload.get('error'))}")
            function_responses.append(parts[0])

        messages.append(types.Content(role="user", parts=function_responses))

    print(f"Error: the agent did not finish within {MAX_ITERATIONS} iterations.")
    sys.exit(1)


if __name__ == "__main__":
    main()
