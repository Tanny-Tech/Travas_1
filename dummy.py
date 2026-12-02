from dotenv import load_dotenv
from google import genai
from rich.console import Console

load_dotenv()
console = Console()
client = genai.Client()

while True:
    query = input("Feel free to ask (or 'exit' to quit): ").strip()
    if not query or query.lower() == "exit":
        break
    
##STREAMING MAKES RESPONSE FASTER 
    stream = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=query,
        stream=True,
    )

    console.print("[bold cyan]gemini:: [/bold cyan]", end="")
    for event in stream:
        if event.event_type == "step.delta" and event.delta.type == "text":
            console.print(event.delta.text, end="", highlight=False)
    print()