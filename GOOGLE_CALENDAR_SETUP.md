# Google Calendar Setup Guide - COB

This guide explains how to enable Google Calendar API for appointment booking.

## ⚠️ Very Important: Difference Between API Key and OAuth 2.0 Credentials

**Google Calendar API requires OAuth 2.0 Credentials, not an API Key!**

### ❌ API Key (Not Sufficient!)
- Used only for accessing some public services (like Gemini API)
- **Does not work with Calendar API** because it cannot access user data
- If you created an API Key, **do not use it** for booking appointments

### ✅ OAuth 2.0 Client ID (Desktop app) - This is what we need!
- Requires user consent to access their calendar
- Allows creating/editing/deleting events in Google Calendar
- Downloaded as a JSON file → this is the required `credentials.json`

**Summary**: When creating Credentials, choose **"OAuth client ID"** and not **"API key"**!

---

## Steps:

### 1. Create a Project in Google Cloud Console

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. From the top menu, select a new project or use an existing one
4. Create a new project named "COB Calendar" (or any name you prefer)

### 2. Enable Required APIs

1. In Google Cloud Console, go to **APIs & Services** > **Library**
2. Search for **Google Calendar API** and enable it
3. Search for **Google Drive API** and enable it (for attachments - optional)

### 3. Create OAuth 2.0 Credentials ⭐ (This is what's required!)

**⚠️ Make sure you choose "OAuth client ID" and not "API key"!**

**Two ways to access:**

**First Method (from OAuth Overview page):**
1. If you are on the **OAuth Overview** page and see the **"Create OAuth client"** button
2. Click **"Create OAuth client"** directly
3. Proceed to step 4 below

**Second Method (traditional method):**
1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth client ID** (⚠️ not API key!)

**After reaching the OAuth client creation page:**
3. If you are asked to set up **OAuth consent screen** (usually happens only the first time):
   - Choose **External** (for development) or **Internal** (if you have Google Workspace)
   - Fill in the required fields:
     - **App name**: COB Appointment System
     - **User support email**: Your email address
     - **Developer contact information**: Your email address
   - In **Scopes**, add:
     - `https://www.googleapis.com/auth/calendar`
     - `https://www.googleapis.com/auth/drive.file`
   - Save and continue

4. On the **Create OAuth client** page:
   - **Application type**: Choose **Desktop app**
   - **Name**: COB Calendar Client
   - Click **Create**
5. A dialog box will appear - click **Download JSON**
6. Name the file `credentials.json` and place it in the project root directory (`D:\cob\`)

**✅ How to verify the file is correct:**
- Open `credentials.json` in a text editor
- It should contain the key `"installed"` at the beginning (like: `{"installed": {...}}`)
- If it contains `"type": "service_account"` then this is not the correct file (this is a Service Account, not an OAuth Client)

### 4. First-Time Authentication

On first run of the application after placing `credentials.json`:

1. Run the application: `python app.py`
2. When you try to book an appointment, the browser will open automatically
3. Sign in with the Google account whose calendar you want to use
4. Approve the required permissions
5. `token.json` will be saved automatically in the root directory
6. After that, you won't need to authenticate again (until the token expires)

### 5. Important Notes

- **credentials.json**: Sensitive file - do not upload it to Git! (should be in `.gitignore`)
- **token.json**: Created automatically after first authentication
- If you delete `token.json`, you will need to authenticate again
- If you have Google Workspace, you can use **Internal** in OAuth consent screen

### 6. Testing the Setup

After placing `credentials.json`:

```bash
python app.py
```

Then try booking an appointment through the API, it should work without errors!

## Environment Variables (Optional)

You can change paths via environment variables:

```bash
# PowerShell (Windows)
$env:GOOGLE_CREDENTIALS_FILE="C:\path\to\credentials.json"
$env:GOOGLE_TOKEN_FILE="C:\path\to\token.json"
$env:GOOGLE_CALENDAR_ID="primary"  # or specific calendar ID

# Then run
python app.py
```

## Troubleshooting

### Error: "No such file or directory: 'credentials.json'"
- Make sure the `credentials.json` file exists in the root directory (`D:\cob\`)
- Or specify the path via `GOOGLE_CREDENTIALS_FILE`

### Error: "Access blocked: This app's request is invalid"
- Make sure the OAuth consent screen is set up correctly
- Make sure the required Scopes are added

### Error: "Invalid client secrets"
- Make sure the `credentials.json` file is correct and hasn't been corrupted
- Try downloading it again from Google Cloud Console

### Created API Key Instead of OAuth 2.0 Credentials
If you created an API key by mistake:
- **Do not use it** - API key does not work with Calendar API
- Follow the steps in section 3 above to create **OAuth client ID** (Desktop app)
- A JSON file will be downloaded - this is the `credentials.json` you need
- The correct `credentials.json` file content contains `"installed"` and not `"type": "service_account"`
