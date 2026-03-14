from typing import List
from langchain_openai import OpenAI, ChatOpenAI
from langchain.agents import initialize_agent, AgentType
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from greatflow.services.google_services import GmailService, CalendarService, SheetsService
from greatflow.utils.logger import ai_logger

class EmailSchema(BaseModel):
    to: str = Field(description="Recipient email address")
    subject: str = Field(description="Email subject")
    body: str = Field(description="Email body")

class CalendarSchema(BaseModel):
    summary: str = Field(description="Event summary/title")
    start_time: str = Field(description="Start time in ISO format (e.g., 2023-10-27T10:00:00Z)")
    end_time: str = Field(description="End time in ISO format")
    description: str = Field(default="", description="Event description")

class SheetSchema(BaseModel):
    spreadsheet_id: str = Field(description="The ID of the spreadsheet")
    range_name: str = Field(description="The range to append to (e.g., 'Sheet1!A1')")
    values: List[str] = Field(description="List of values to append as a row")

def get_agent_executor(user_token):
    """
    Initializes and returns a LangChain agent executor configured with Google services.
    """
    try:
        # Use ChatOpenAI for better structured instruction following
        llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0)
        gmail = GmailService(user_token)
        calendar = CalendarService(user_token)
        sheets = SheetsService(user_token)

        tools = [
            StructuredTool.from_function(
                func=gmail.send_email,
                name="send_email",
                description="Send an email via Gmail. Arguments: to, subject, body",
                args_schema=EmailSchema
            ),
            StructuredTool.from_function(
                func=calendar.create_event,
                name="create_calendar_event",
                description="Create an event in Google Calendar. Arguments: summary, start_time, end_time, description",
                args_schema=CalendarSchema
            ),
            StructuredTool.from_function(
                func=sheets.append_row,
                name="append_to_sheet",
                description="Append a row of data to a Google Sheet. Arguments: spreadsheet_id, range_name, values",
                args_schema=SheetSchema
            )
        ]

        return initialize_agent(
            tools,
            llm,
            agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True
        )
    except Exception as e:
        ai_logger.error(f"Failed to initialize AI agent: {str(e)}")
        raise e
