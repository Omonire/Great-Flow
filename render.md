# Hosting GreatFlow on Render

This guide provides step-by-step instructions on how to manually host GreatFlow on [Render](https://render.com/).

## 1. Prerequisites

- A GitHub, GitLab, or Bitbucket account.
- A Render account.
- An OpenAI API Key.
- Google OAuth Credentials (Client ID and Client Secret).

## 2. Prepare Your Repository

Ensure your code is pushed to a repository on GitHub, GitLab, or Bitbucket.

## 3. Create a Web Service on Render

1.  Log in to your [Render Dashboard](https://dashboard.render.com/).
2.  Click **New +** and select **Web Service**.
3.  Connect your repository.
4.  Configure the following settings:
    - **Name:** `greatflow` (or your preferred name)
    - **Environment:** `Python 3`
    - **Region:** Choose the region closest to you.
    - **Branch:** `main` (or your deployment branch)
    - **Build Command:** `./build.sh`
    - **Start Command:** `gunicorn app:app`

## 4. Configure Environment Variables

In the **Environment** tab of your Render Web Service, add the following environment variables:

| Key | Value |
| :--- | :--- |
| `SECRET_KEY` | A long, random string for Flask sessions. |
| `GOOGLE_CLIENT_ID` | Your Google OAuth Client ID. |
| `GOOGLE_CLIENT_SECRET` | Your Google OAuth Client Secret. |
| `OPENAI_API_KEY` | Your OpenAI API Key. |
| `SUPER_ADMIN_EMAIL` | The email address of the super admin. |
| `PRODUCTION` | `True` |
| `DATABASE_URL` | (Optional) Your external PostgreSQL database URL. |

## 5. Database Persistence

### Using Render PostgreSQL (Recommended)

1.  Create a **New PostgreSQL** database on Render.
2.  Once created, copy the **Internal Database URL**.
3.  Go back to your GreatFlow Web Service, and in the **Environment** tab, add `DATABASE_URL` with the Internal Database URL you just copied.

### Using SQLite with Persistent Disk

If you prefer to use SQLite, you must use Render's **Persistent Disks** to ensure your data is not lost when the service restarts.

1.  In your Web Service settings, go to the **Disks** tab.
2.  Click **Add Disk**.
3.  Set the **Name** to `sqlite-data`.
4.  Set the **Mount Path** to `/app/instance`.
5.  Set the **Size** (e.g., 1 GB).

GreatFlow is configured to look for the database in `instance/greatflow.db` by default.

## 6. Update Google OAuth Redirect URI

After your service is deployed, Render will provide you with a URL (e.g., `https://greatflow.onrender.com`).

1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Navigate to **APIs & Services > Credentials**.
3.  Edit your OAuth 2.0 Client ID.
4.  Under **Authorized redirect URIs**, add: `https://your-app-name.onrender.com/login/callback` (replace `your-app-name` with your actual Render URL).

## 7. Verify Deployment

Once the build is finished and the service is live, visit your Render URL. You should see the GreatFlow landing page. Try logging in with your Google account to verify the integration.
