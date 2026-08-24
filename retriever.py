import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

tavily_key = os.getenv("TAVILY_API_KEY")
tavily_client = TavilyClient(api_key=tavily_key)

def fetch_search_results(query: str, max_results: int = 3):
	print(f"Searching for: '{query}'...\n")
	response = tavily_client.search(
		query=query,
		search_depth="advanced",
		max_results=max_results
	)
	return response.get("results", [])

if __name__ == "__main__":
	sample_query = "Delhi police nail baton protests"
	results = fetch_search_results(sample_query)

	for i, res in enumerate(results, 1):
		print(f"[{i}] {res.get('title')}\nURL: {res.get('url')}\nSnippet: {res.get('content')[:200]}...\n" + "-"*50)