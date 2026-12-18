import os
import markdown2
import pdfkit
from typing import Any

from llama_index.core.llms.llm import LLM
from llama_index.core.workflow import (
    step,
    Context,
    Workflow,
    Event,
    StartEvent,
    StopEvent,
)

from tools.flights import find_flights
from tools.hotels import find_hotels
from tools.places import find_places_to_visit

from agents.deligator import extract_tour_information
from agents.itinerary_writer import write_itinerary


class GotDataForFlights(Event):
    city_from: str
    city_to: str
    departure_date: str
    return_date: str


class GotTourPlanningRequest(Event):
    city: str


class GotHotelsData(Event):
    city: str
    check_in_date: str
    check_out_date: str


class FetchedFlightsData(Event):
    flights_info: str


class FetchedPlacesToVisit(Event):
    places_info: str


class FetchedHotelsData(Event):
    hotels_info: str


class TourPlannerWorkflow(Workflow):
    def __init__(
        self,
        *args: Any,
        llm: LLM,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.llm = llm

    @step
    async def deligate_tasks(
        self, ctx: Context, ev: StartEvent
    ) -> GotDataForFlights | GotHotelsData | GotTourPlanningRequest | StopEvent:
        query = ev.query
        await ctx.store.set("query", query)
        extracted_info = await extract_tour_information(query, self.llm)
        if not extracted_info.tour_info:
            return StopEvent(
                result=f"Failed to plan the tour. Possible reason: {extracted_info.reasoning}"
            )
        await ctx.store.set("destination", extracted_info.tour_info.destination)
        ctx.send_event(
            GotDataForFlights(
                city_from=extracted_info.tour_info.airport_from,
                city_to=extracted_info.tour_info.airport_to,
                return_date=extracted_info.tour_info.return_date,
                departure_date=extracted_info.tour_info.departure_date,
            )
        )
        ctx.send_event(
            GotTourPlanningRequest(
                city=extracted_info.tour_info.destination,
            )
        )
        ctx.send_event(
            GotHotelsData(
                city=extracted_info.tour_info.destination,
                check_in_date=extracted_info.tour_info.departure_date,
                check_out_date=extracted_info.tour_info.return_date,
            )
        )

    @step
    async def find_flights_step(self, ev: GotDataForFlights) -> FetchedFlightsData:
        flights_info = find_flights(
            ev.city_from, ev.city_to, ev.departure_date, ev.return_date
        )
        return FetchedFlightsData(flights_info=flights_info)

    @step
    async def find_hotels_step(self, ev: GotHotelsData) -> FetchedHotelsData:
        hotels_info = find_hotels(ev.city, ev.check_in_date, ev.check_out_date)
        return FetchedHotelsData(hotels_info=hotels_info)

    @step
    async def find_sights_step(
        self, ev: GotTourPlanningRequest
    ) -> FetchedPlacesToVisit:
        sights_info = find_places_to_visit(ev.city)
        return FetchedPlacesToVisit(places_info=sights_info)

    @step
    async def print_itinerary(
        self,
        ctx: Context,
        ev: FetchedFlightsData | FetchedHotelsData | FetchedPlacesToVisit,
    ) -> StopEvent:
        print("\n> Writing itinerary. This may take a minute...\n")
        query = await ctx.store.get("query")
        destination = await ctx.store.get("destination")
        events = ctx.collect_events(
            ev, [FetchedFlightsData, FetchedHotelsData, FetchedPlacesToVisit]
        )
        if events is None:
            return None

        flights_ev, hotels_ev, places_ev = events
        itinerary = await write_itinerary(
            query,
            destination,
            flights_info=flights_ev.flights_info,
            hotels_info=hotels_ev.hotels_info,
            sights_info=places_ev.places_info,
            llm=self.llm,
        )
        md_file = "itinerary.md"
        pdf_file = "itinerary.pdf"

        with open(md_file, "w", encoding="utf-8") as f:
            f.write(itinerary)

        html_content = markdown2.markdown(
            itinerary,
            extras=[
                "tables",
                "fenced-code-blocks",
                "strike",
                "task_list",
            ]
        )
        html_template = f"""<!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                }}
                th {{
                    background: #1976d2;
                    color: white;
                    padding: 10px;
                    border: 1px solid #ddd;
                }}
                td {{
                    padding: 10px;
                    border: 1px solid #ddd;
                }}
                tr:nth-child(even) {{
                    background: #f5f5f5;
                }}
                img {{
                    width: 250px;
                    border-radius: 10px;
                    margin: 10px 0;
                }}
                h1 {{
                    color: #1565c0;
                }}
                h2 {{
                    color: #1976d2;
                    border-bottom: 2px solid #1976d2;
                    padding-bottom: 6px;
                }}
                body {{
                    font-family: Arial, sans-serif;
                    font-size: 15px;
                    line-height: 1.6;
                    color: #333;
                    margin: 25px;
                }}
                h1, h2, h3 {{
                    margin: 1rem 0;
                    padding: 0;
                }}
                p {{
                    margin: 1rem 0;
                }}
                .itinerary-day {{
                    border: 1px solid #ccc;
                    padding: 1rem;
                    margin-bottom: 1rem;
                }}
                .flight-info {{
                    background-color: #f4f4f4;
                    padding: 1rem;
                    border-radius: 5px;
                    margin-bottom: 1rem;
                }}
                .accommodation {{
                    background-color: #f9f9f9;
                    padding: 1rem;
                    border-radius: 5px;
                    margin-bottom: 1rem;
                }}
            </style>
        </head>
        <body>
        <div class="itinerary">{html_content}</div>
        </body>
        </html>"""

        # Configure pdfkit to use the path of wkhtmltopdf
        def get_pdfkit_config():
            return pdfkit.configuration(wkhtmltopdf="C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe")

        # Set PDF options including encoding and margins
        pdf_options = {
            'encoding': 'UTF-8',
            'page-size': 'A4',
            'disable-smart-shrinking': None,
            "load-error-handling": "ignore",
            "load-media-error-handling": "ignore",
            'margin-top': '20mm',
            'margin-right': '20mm',
            'margin-bottom': '20mm',
            'margin-left': '20mm',
        }

        try:
            # Generate PDF from HTML template
            pdfkit.from_string(
                html_template,
                pdf_file,
                configuration=get_pdfkit_config(),
                options=pdf_options
            )
            print("\n> Done writing itinerary! Opening PDF...\n")
           # return StopEvent(result=pdf_file)

        except Exception as e:
            print(f"\n> PDF warning: {e}")
            # Save HTML content for debugging
            with open("debug.html", "w", encoding="utf-8") as f:
                f.write(html_template)

        if os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 0:
            print("\n> Using generated PDF...\n")
            return StopEvent(result=pdf_file)

        print("\n> PDF not created. Falling back to Markdown...\n")
        return StopEvent(result=md_file)