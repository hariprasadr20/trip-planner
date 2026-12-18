import sys
import asyncio
import webbrowser
from dotenv import load_dotenv
from llama_index.llms.google_genai import GoogleGenAI
from workflow import TourPlannerWorkflow


async def main():
    load_dotenv()

    llm = GoogleGenAI(
        model="gemini-3.6-flash"
    )

    workflow = TourPlannerWorkflow(
        llm=llm,
        verbose=False,
        timeout=240.0,
    )

    query = sys.argv[1]

    # Retry if Gemini is temporarily overloaded
    for attempt in range(3):
        try:
            result = await workflow.run(query=query)
            break
        except Exception as e:
            if "503" in str(e) and attempt < 2:
                print(f"Gemini busy. Retrying ({attempt+1}/3)...")
                await asyncio.sleep(5)
            else:
                print(f"ERROR: {e}")
                return

    if ".pdf" in result:
        print("\n> Opening PDF itinerary...\n")
    else:
        print("\n> Opening Markdown itinerary...\n")

    webbrowser.open(result)


if __name__ == "__main__":
    asyncio.run(main())