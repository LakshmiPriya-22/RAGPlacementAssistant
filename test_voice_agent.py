from voice.voice_output import listen
from agent.agent import run_agent

query = listen()

print("\nQuestion:", query)

result = run_agent(query)

print("\nAnswer:\n")

print(result)