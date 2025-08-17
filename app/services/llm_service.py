import os
import json
from textwrap import dedent
from dotenv import load_dotenv
import requests
from langchain_groq import ChatGroq

load_dotenv()

LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "llama3-8b-8192")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT")
REVERSE_SYSTEM_PROMPT = os.getenv("REVERSE_SYSTEM_PROMPT")
Groq_API_KEY = os.getenv("Groq_API_KEY")

FORMATTED_SYSTEM_PROMPT = dedent(SYSTEM_PROMPT)  
FORMATTED_REVERSE_SYSTEM_PROMPT = dedent(REVERSE_SYSTEM_PROMPT) 


class LLMService:
    def __init__(self, mode: str):
        self.mode = mode
        if mode == "mock":
            self.system_prompt = FORMATTED_SYSTEM_PROMPT
        elif mode == "reverse":
            self.system_prompt = FORMATTED_REVERSE_SYSTEM_PROMPT
        else:
            raise ValueError("Invalid LLM mode. Use 'mock' or 'reverse'.")

        # Initialize ChatGroq LLM
        self.llm = ChatGroq(
            groq_api_key=Groq_API_KEY,
            model=LLM_MODEL_NAME
        )

    def generate(self, payload_data: dict, max_tokens: int = 1000, temperature: float = 1.0) -> dict:
        schema = payload_data.get("schema", {})
        request_input = payload_data.get("input", {})

        instruction = ""
        if self.mode == "mock":
            instruction = schema.pop(
                "instruction", "") if "instruction" in schema else ""

            prompt_input = {
                "schema": schema,
                "input": request_input
            }

            user_prompt = json.dumps(prompt_input, indent=2)
            if instruction:
                user_prompt += f"\n\n# Instruction: \n{instruction.strip()}"

        elif self.mode == "reverse":
            user_prompt = json.dumps(payload_data, indent=2)

        else:
            raise ValueError("Invalid mode")

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        try:
            response = self.llm.invoke(
                messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            reply = response.content.strip()
            print(reply)
            if "Here is the generated JSON schema for the provided input:" in reply:
                reply = reply.split("Here is the generated JSON schema for the provided input:")[1].split("\n")[0]

            return json.loads(reply)
        except Exception as e:
            raise Exception(f"LLM generation failed: {str(e)}")
