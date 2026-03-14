from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from flask import session

class GoogleService:
    def __init__(self, token):
        from flask import current_app
        self.credentials = Credentials(
            token=token.get('access_token'),
            refresh_token=token.get('refresh_token'),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=current_app.config['GOOGLE_CLIENT_ID'],
            client_secret=current_app.config['GOOGLE_CLIENT_SECRET'],
            scopes=token.get('scope')
        )

        # Check if token is expired and refresh if necessary
        if self.credentials.expired and self.credentials.refresh_token:
            self.credentials.refresh(Request())

class GmailService(GoogleService):
    def __init__(self, token):
        super().__init__(token)
        self.service = build('gmail', 'v1', credentials=self.credentials)

    def send_email(self, to, subject, body):
        import base64
        from email.mime.text import MIMEText

        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

        try:
            self.service.users().messages().send(userId='me', body={'raw': raw}).execute()
            return f"Email sent to {to}"
        except Exception as e:
            return f"Error sending email: {str(e)}"

    def list_messages(self, query='', max_results=10):
        try:
            results = self.service.users().messages().list(userId='me', q=query, maxResults=max_results).execute()
            messages = results.get('messages', [])
            return messages
        except Exception as e:
            return f"Error listing messages: {str(e)}"

class CalendarService(GoogleService):
    def __init__(self, token):
        super().__init__(token)
        self.service = build('calendar', 'v3', credentials=self.credentials)

    def create_event(self, summary, start_time, end_time, description=''):
        event = {
            'summary': summary,
            'description': description,
            'start': {
                'dateTime': start_time,
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_time,
                'timeZone': 'UTC',
            },
        }
        try:
            event = self.service.events().insert(calendarId='primary', body=event).execute()
            return f"Event created: {event.get('htmlLink')}"
        except Exception as e:
            return f"Error creating event: {str(e)}"

    def list_events(self, max_results=10):
        from datetime import datetime
        now = datetime.utcnow().isoformat() + 'Z'
        try:
            events_result = self.service.events().list(calendarId='primary', timeMin=now,
                                                maxResults=max_results, singleEvents=True,
                                                orderBy='startTime').execute()
            events = events_result.get('items', [])
            return events
        except Exception as e:
            return f"Error listing events: {str(e)}"

class SheetsService(GoogleService):
    def __init__(self, token):
        super().__init__(token)
        self.service = build('sheets', 'v4', credentials=self.credentials)

    def create_spreadsheet(self, title):
        spreadsheet = {
            'properties': {
                'title': title
            }
        }
        try:
            spreadsheet = self.service.spreadsheets().create(body=spreadsheet, fields='spreadsheetId').execute()
            return f"Spreadsheet created with ID: {spreadsheet.get('spreadsheetId')}"
        except Exception as e:
            return f"Error creating spreadsheet: {str(e)}"

    def append_row(self, spreadsheet_id, range_name, values):
        body = {
            'values': [values]
        }
        try:
            result = self.service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id, range=range_name,
                valueInputOption='RAW', body=body).execute()
            return f"{result.get('updates').get('updatedCells')} cells appended."
        except Exception as e:
            return f"Error appending row: {str(e)}"
