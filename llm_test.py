import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def test_llm():
	response = client.chat.completions.create(
		model="openai/gpt-oss-20b",
		messages=[
			{"role": "system", "content": "You are a concise AI assistant."},
			{"role": "user", "content": "Explain what Retrieval-Augmented Generation (RAG) is in 2 short bullet points."}
		]
	)
	print(response.choices[0].message.content)

if __name__ == "__main__":
	print("Testing Groq LLM inference...\n")
	test_llm()