# VoyageAI – AI Travel Planner

VoyageAI is a conversational travel planning application built with Python. The idea behind the project is to make planning a trip a little easier by bringing flight options, accommodation and places to visit together in one itinerary.

Instead of filling out a long form, users can describe their trip through a chat interface. The application remembers the details shared during the conversation, asks for missing information and starts planning once it has enough information to work with.

## Features

- Chat-based travel planning using Google Gemini.
- Remembers travel details within a chat, including the departure city, destination, dates, budget, number of travellers, hotel preferences and interests.
- Asks follow-up questions when required trip details are missing.
- Searches for flight options, hotels and popular attractions through SerpAPI.
- Includes hotel and attraction images when available.
- Creates a structured, day-by-day itinerary based on the travel request and retrieved information.
- Provides a PDF download, with Markdown as a fallback if PDF generation fails.
- Allows users to start a new conversation with a fresh travel state.
- Includes a command-line option for generating an itinerary directly from a travel request.

## Tech Stack

| Technology | Usage |
| --- | --- |
| Python | Application logic |
| Streamlit | Chat interface |
| LlamaIndex | LLM integration and event-driven workflow |
| Google Gemini | Travel information extraction and itinerary writing |
| SerpAPI | Google Flights, Google Hotels, Google Search and Google Images |
| Pydantic | Structured travel state and LLM responses |
| Asyncio | Asynchronous execution |
| Markdown2, PDFKit, wkhtmltopdf | Itinerary formatting and PDF generation |
| Python-dotenv | Loading API credentials |

## How It Works

1. The user describes a trip in the Streamlit chat.
2. Gemini extracts new or corrected details into a Pydantic travel state. The chatbot checks whether the departure city, destination, departure date and return date or duration have been collected.
3. Once the required information is available, the chatbot creates a travel request and passes it to the LlamaIndex workflow.
4. The workflow extracts airport codes and dates, then delegates flight, hotel and sightseeing searches to separate tools.
5. The retrieved information is collected and passed to the itinerary-writing component, which uses Gemini to prepare a Markdown travel plan.
6. The application saves the itinerary and attempts to convert it to PDF. If PDF generation is unsuccessful, the Markdown version is available as a fallback.

```mermaid
flowchart TD
    A[Streamlit chat] --> B[Gemini and travel state]
    B --> C{Required details collected?}
    C -->|No| D[Ask a follow-up question]
    D --> A
    C -->|Yes| E[LlamaIndex workflow]
    E --> F[Flight search]
    E --> G[Hotel search]
    E --> H[Sightseeing search]
    F --> I[Itinerary writer]
    G --> I
    H --> I
    I --> J[Markdown itinerary]
    J --> K[PDF export]
    J --> L[Markdown fallback]
```

## Project Structure

```text
VoyageAI/
├── agents/
│   ├── deligator.py          # Extracts structured trip information
│   └── itinerary_writer.py   # Writes the final travel plan
├── tools/
│   ├── flights.py            # Flight search
│   ├── hotels.py             # Hotel search
│   ├── images.py             # Image search
│   └── places.py             # Sightseeing search
├── app.py                    # Streamlit interface
├── chatbot.py                # Conversation and workflow management
├── models.py                 # Pydantic data models
├── prompts.py                # LLM prompts
├── workflow.py               # Travel planning and itinerary export
├── run.py                    # Command-line entry point
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python (3.11 is a suggested starting version; dependency compatibility may vary).
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).
- A SerpAPI key from [SerpAPI](https://serpapi.com/).
- [wkhtmltopdf](https://wkhtmltopdf.org/downloads.html) for PDF export.

### 1. Download the project

On GitHub, select **Code > Download ZIP**, extract the archive and open the project folder in a terminal.

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

An isolated Python environment is recommended but not required.

### 3. Configure the API keys

Create a `.env` file in the project root using `.env.example` as a template:

```dotenv
GOOGLE_API_KEY=your_google_api_key
SERPAPI_KEY=your_serpapi_key
```

Do not commit this file or share your credentials.

The current source uses `gemini-3.6-flash` in `app.py` and `run.py`. If that model is not available to your Google account, replace the model identifier in both files (including both initialization points in `app.py`) with a supported Gemini model.

### 4. Configure PDF generation

The current implementation in `workflow.py` expects wkhtmltopdf at this Windows path:

```text
C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe
```

Install wkhtmltopdf there or change the path in `get_pdfkit_config()` to match your installation. For another operating system, adjust the executable path accordingly. The application is designed to fall back to Markdown if PDF export fails.

### 5. Start the application

```bash
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Example Travel Request

> I want to travel from Mumbai to Singapore from 10 February 2027 to 15 February 2027. We are two travellers with a budget of ₹1,00,000, and we are interested in sightseeing and local food.

VoyageAI collects the trip details, searches for travel options and prepares an itinerary. The generated document can include flight information, hotel recommendations, attraction images and a day-by-day schedule.

## Command-Line Usage

The project also supports running a complete travel request without the Streamlit interface:

```bash
python run.py "Plan a trip from Mumbai to Singapore from 10 February 2027 to 15 February 2027 for two travellers"
```

The application attempts to open the generated PDF or Markdown file in the browser.

## Current Limitations

- This is a planning tool, not a booking platform. It does not purchase tickets or reserve rooms.
- Flight and hotel information depends on external API results and can change. Prices and availability should be verified before booking.
- Budget and hotel preferences guide itinerary writing; they are not enforced as strict search filters.
- Conversation details are kept in the current session rather than a permanent database.
- Generated files use fixed names (`itinerary.md` and `itinerary.pdf`), so a new request can overwrite a previous itinerary. A failed PDF export can also leave an older PDF in place.
- API usage limits, model availability and image availability can affect results.

## Future Improvements

Some improvements I would like to explore are saving previous trips, adding stronger budget-based filters, improving date validation and generating separate itinerary files for each request.