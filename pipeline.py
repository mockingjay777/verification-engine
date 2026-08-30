import os
from dotenv import load_dotenv
from tavily import TavilyClient
from groq import Groq

load_dotenv()
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def fact_check_claim(claim: str):
	print(f"Analyzing claim: '{claim}'...\n")
	print(f"Searching the web for live evidence...")
	search_response = tavily_client.search(query=claim, search_depth="advanced", max_results=3)
	results = search_response.get("results", [])

	context_text = ""
	for i, res in enumerate(results, 1):
		context_text += f"Source [{i}]: {res.get('title')}\nURL: {res.get('url')}\nContent: {res.get('content')}\n\n"

	if not context_text:
		return "No relevant information found on the web to verify this claim"

	print("Evaluating evidence...\n")

	system_prompt = """You are a highly accurate fact-checking AI.
	Your job is to verify the user's claim based STRICTLY on the provided context.
	Do not use outside knowledge. If the context does not contain enough information, state that clearly.

	Format your response exactly like this:
	**VERDICT:** [True / False / Unverified / Misleading]
	**EXPLANATION:** [1-2 short paragraphs explaining why, citing the Source numbers like [1] or [2].]"""

	user_prompt = f"CLAIM TO VERIFY: {claim}\n\nCONTEXT FROM WEB SEARCH: \n{context_text}"

	chat_completion = groq_client.chat.completions.create(
		model="openai/gpt-oss-20b",
		messages=[
			{"role": "system", "content": system_prompt},
			{"role": "user", "content": user_prompt}
		]
	)

	return chat_completion.choices[0].message.content

if __name__ == "__main__":
	while True:
		claim_input = input("\nEnter a claim to verify (or type 'exit' to quit): ").strip()
		if claim_input.lower() == "exit":
			print("Exiting verification engine.")
			break
		if not claim_input:
			continue
	
		final_verdict = fact_check_claim(claim_input)
		print("\n" + "=" * 60)
		print(final_verdict)
		print("=" * 60)