import os
from dotenv import load_dotenv
from tavily import TavilyClient
from groq import Groq

load_dotenv()
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_search_queries(claim: str):
	"""Agent 1 : Breaks down the complex claim into targeted search queries."""
	system_prompt = """You are  an expert search strategist.
	Break down the user's claim into up to 3 distinct, objective web search queries to verify it.
	Strip away emotional bias. Target the core facts.
	Output ONLY the queries, one per line. Do not include numbers, bullet points, quotes, or any extra text."""

	response = groq_client.chat.completions.create(
		model="openai/gpt-oss-20b",
		messages=[
			{"role": "system", "content": system_prompt},
			{"role": "user", "content": f"CLAIM: {claim}"}
		],
		temperature = 0.2
	)

	raw_output = response.choices[0].message.content
	queries = [q.strip() for q in raw_output.strip().split('\n') if q.strip()]
	return queries[:3]

def fact_check_claim(claim: str):
	print(f"Analyzing claim: '{claim}'...\n")

	print("Agent 1: Formulating search strategy...")
	search_queries = generate_search_queries(claim)
	for i, q in enumerate(search_queries, 1):
		print(f"Query {i} : {q}")

	print(f"\nAgent 2: Searching the web for live evidence...")
	context_text = ""
	source_counter = 1

	for query in search_queries:
		search_response = tavily_client.search(query=query, search_depth="advanced", max_results=2)
		results = search_response.get("results", [])

		for res in results:
			context_text += f"Source [{i}]: {res.get('title')}\nURL: {res.get('url')}\nContent: {res.get('content')}\n\n"
			source_counter += 1

	if not context_text:
		return "No relevant information found on the web to verify this claim"

	print("Agent 3: Evaluating evidence...\n")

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
		],
		temperature=0.1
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
		print("\n" + "=" * 70)
		print(final_verdict)
		print("=" * 70)