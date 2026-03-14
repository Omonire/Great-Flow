# GreatFlow AI Automation Platform

GreatFlow is a production-ready AI automation platform that allows users to connect their Google accounts and automate workflows using natural language instructions. 🌊

## 🚀 Features

- **Natural Language Workflows:** Use AI to interpret and execute tasks across Google services.
- **Google Workspace Integration:** Support for Gmail (send/list), Google Calendar (create/list), and Google Sheets (create/append).
- **Credit-Based Usage:** Integrated system to track and manage AI usage credits.
- **Secure Authentication:** Google OAuth 2.0 with CSRF protection and thread-safe session handling.
- **Super Admin Dashboard:** Manage users, monitor activity logs, adjust credits, and maintain the database.
- **Modular Architecture:** Cleanly separated layers for AI logic, service integrations, models, and routes.
- **Structured Logging:** Comprehensive logs for system, AI execution, and authentication activity.
- **Tailwind UI:** A modern, responsive landing page and functional dashboard.

## 🛠 Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLAlchemy, SQLite
- **AI Orchestration:** LangChain, OpenAI
- **Security:** Flask-Login, Flask-WTF (CSRF), Google OAuth
- **Frontend:** HTML5, Tailwind CSS, Jinja2

## 📦 Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd greatflow
   ```

2. **Set up a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your credentials:
   ```env
   SECRET_KEY=your-secret-key
   GOOGLE_CLIENT_ID=your-google-client-id
   GOOGLE_CLIENT_SECRET=your-google-client-secret
   OPENAI_API_KEY=your-openai-api-key
   SUPER_ADMIN_EMAIL=admin@greatflow.ai
   ```

## 🚀 Running the Application

To start the platform, simply run:
```bash
python app.py
```
The application will automatically initialize the SQLite database if it doesn't exist and start the Flask server on `http://localhost:5000`.

## ☁️ Deployment to Vercel

GreatFlow is ready to be hosted on Vercel as a serverless application.

### Important: Database Persistence
Vercel's filesystem is read-only and ephemeral. If you use the default SQLite database, **your data will be lost** whenever the serverless function restarts. For a production deployment on Vercel:
1.  **Use an external database:** Connect to a hosted PostgreSQL instance (e.g., Supabase, Neon, or Railway).
2.  **Environment Variables:** Set the `DATABASE_URL` environment variable in Vercel to point to your hosted database (e.g., `postgresql://user:pass@host:port/dbname`).

### Deployment Steps:
1.  **Install Vercel CLI:** `npm i -g vercel`
2.  **Deploy:** Run `vercel` in the root directory.
3.  **Configure Environment Variables:** In the Vercel Dashboard, add your `.env` variables (GOOGLE_CLIENT_ID, OPENAI_API_KEY, etc.).
4.  **Redirect URI:** Ensure your Google OAuth Redirect URI is updated to your Vercel deployment URL (e.g., `https://your-app.vercel.app/login/callback`).

## 🛡 Security & Design

- **Thread-Safety:** OAuth clients are initialized within request contexts to prevent session bleeding between users.
- **CSRF Protection:** All forms and OAuth flows are protected against CSRF attacks.
- **Data Persistence:** Uses SQLAlchemy models for robust data management and local SQLite persistence.
- **Extensibility:** The modular service layer allows for easy addition of more Google services or third-party integrations.

## 📄 License

This project is licensed under the MIT License.
