"""
chatbot.py

Main conversation manager for VoyageAI.
"""

from __future__ import annotations

import logging
from typing import List

from llama_index.core.llms.llm import LLM
from llama_index.core.prompts import PromptTemplate

from models import (
    ChatResponse,
    ChatResult,
    TravelState,
    TravelUpdate,
)

from prompts import (
    CHATBOT_PROMPT,
    QUERY_GENERATOR_PROMPT,
)

from workflow import TourPlannerWorkflow


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


class VoyageAI:
    """
    Main AI Conversation Manager.

    Responsibilities
    ----------------
    • Maintain chat history
    • Maintain TravelState
    • Talk to Gemini
    • Generate planning query
    • Execute workflow
    """

    def __init__(self, llm: LLM):

        logger.info("Initializing VoyageAI...")

        self.llm = llm

        self.workflow = TourPlannerWorkflow(
            llm=self.llm,
            timeout=240,
            verbose=False,
        )

        self.messages: List[dict] = []

        self.state = TravelState()

        logger.info("VoyageAI initialized successfully.")

    # =====================================================
    # Conversation Helpers
    # =====================================================

    def _add_user_message(self, message: str) -> None:

        logger.info("User: %s", message)

        self.messages.append(
            {
                "role": "user",
                "content": message,
            }
        )

    def _add_assistant_message(self, message: str) -> None:

        self.messages.append(
            {
                "role": "assistant",
                "content": message,
            }
        )

    def _conversation_text(self) -> str:
        """
        Converts chat history into plain text.
        """

        conversation = []

        for msg in self.messages:

            conversation.append(
                f"{msg['role'].capitalize()}: {msg['content']}"
            )

        return "\n".join(conversation)

    # =====================================================
    # Travel State
    # =====================================================

    def _update_state(
        self,
        updates: TravelUpdate,
    ) -> None:
        """
        Merge newly extracted information
        into the permanent TravelState.
        """

        update_data = updates.model_dump(
            exclude_none=True
        )

        if not update_data:
            return

        logger.info(
            "Updating travel state: %s",
            update_data,
        )

        self.state = self.state.model_copy(
            update=update_data
        )

    def _is_ready(self) -> bool:
        """
        Checks whether enough information
        has been collected to plan the trip.
        """

        if not self.state.source:
            return False

        if not self.state.destination:
            return False

        if not self.state.departure_date:
            return False

        if not (
            self.state.return_date
            or self.state.duration
        ):
            return False

        return True

        # =====================================================
    # Gemini
    # =====================================================

    async def _chat_with_gemini(self) -> ChatResponse:
        """
        Sends the current conversation and travel
        state to Gemini and receives a structured
        ChatResponse.
        """

        logger.info("Talking to Gemini...")

        prompt = PromptTemplate(CHATBOT_PROMPT)

        response = await self.llm.astructured_predict(
            ChatResponse,
            prompt,
            travel_state=self.state.to_prompt(),
            conversation=self._conversation_text(),
        )

        logger.info("Gemini replied successfully.")

        return response

    async def _generate_query(self) -> str:
        """
        Converts the current TravelState into
        one natural planning request.
        """

        logger.info("Generating planning query...")

        prompt = PromptTemplate(
            QUERY_GENERATOR_PROMPT
        )

        query = await self.llm.apredict(
            prompt,
            travel_state=self.state.to_prompt(),
        )

        query = query.strip()

        logger.info("Generated Query:")
        logger.info(query)

        return query

    # =====================================================
    # Workflow
    # =====================================================

    async def _run_workflow(
        self,
        query: str,
    ) -> ChatResult:
        """
        Executes the existing travel planning
        workflow.

        Returns a ChatResult.
        """

        logger.info("Starting workflow...")

        result = await self.workflow.run(
            query=query
        )

        chat_result = ChatResult(
            reply="🎉 Your itinerary has been generated!",
            itinerary_generated=True,
        )

        # -------------------------------------------------
        # Workflow returns the generated file path.
        # -------------------------------------------------

        if isinstance(result, str):

            if result.endswith(".pdf"):
                chat_result.pdf_path = result

            elif result.endswith(".md"):
                chat_result.markdown_path = result

        logger.info("Workflow completed.")

        return chat_result

        # =====================================================
    # Public API
    # =====================================================

    async def chat(
        self,
        user_message: str,
    ) -> ChatResult:
        """
        Main entry point for the UI.

        This method:
        1. Stores the user message
        2. Talks to Gemini
        3. Updates TravelState
        4. Decides whether enough information exists
        5. Generates the planning query
        6. Runs the workflow
        """

        try:

            # --------------------------------------------
            # Save User Message
            # --------------------------------------------

            self._add_user_message(user_message)

            # --------------------------------------------
            # Ask Gemini
            # --------------------------------------------

            response = await self._chat_with_gemini()

            # --------------------------------------------
            # Save Assistant Reply
            # --------------------------------------------

            self._add_assistant_message(
                response.reply
            )

            # --------------------------------------------
            # Update Travel Information
            # --------------------------------------------

            self._update_state(
                response.updates
            )

            logger.info(
                "Current Travel State:"
            )

            logger.info(
                self.state.model_dump()
            )

            # --------------------------------------------
            # Need More Information?
            # --------------------------------------------

            if not self._is_ready():

                return ChatResult(
                    reply=response.reply,
                    itinerary_generated=False,
                )

            logger.info(
                "Travel information complete."
            )

            # --------------------------------------------
            # Generate Planning Query
            # --------------------------------------------

            query = await self._generate_query()

            # --------------------------------------------
            # Run Existing Workflow
            # --------------------------------------------

            result = await self._run_workflow(query=query)
            logger.info(f"Workflow returned: {result}")

            # Keep Gemini's final response

            result.reply = response.reply

            return result

        except Exception as e:

            logger.exception(
                "Chat failed."
            )

            return ChatResult(
                reply=(
                    "Sorry, something went wrong while "
                    "processing your request.\n\n"
                    f"Error: {str(e)}"
                ),
                itinerary_generated=False,
            )