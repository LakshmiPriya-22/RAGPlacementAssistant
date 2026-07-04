from agent.agent import run_agent

query = input("Ask Question: ")

result = run_agent(query)

print("\nRESULT:\n")

print(result)