# S.E.A College Assistant

An official, responsive AI assistant for **S.E.A College of Engineering and Technology (SEACET)**, Bengaluru. Designed to run **24/7 online via Netlify**, installable as a Progressive Web App (PWA) on **Android**, and fully compatible across **every modern browser** (Chrome, Edge, Safari, Firefox, Samsung Internet, Opera, and Brave).

---

## 🌟 Key Features

- **Concise & In-Depth Responses**: Provides quick, concise 1-2 sentence answers by default so clients get fast information immediately. If a client asks "in deep", "in detail", or "deeply", the assistant automatically provides the complete, extensive information.
- **Feedback & 5-Star Rating**: A feedback button opens an interactive modal with a 1-to-5 star rating and comment. Submissions are sent server-to-server through Resend to the inbox configured in `FEEDBACK_EMAIL`.
- **100% Email Privacy**: The recipient email is never exposed in client-side HTML, CSS, JavaScript, or browser network logs. All dispatches occur on the secure backend/serverless side.
- **Netlify Deployment**: Uses Netlify Functions and a client-side offline fallback engine, so no personal computer needs to remain running. Availability and function limits depend on the Netlify account and plan.
- **Android App & PWA Experience**: Features a Web App Manifest (`manifest.json`) and Service Worker (`sw.js`). Android and desktop users can tap **"Install App"** or **"Add to Home Screen"** to run the assistant full-screen as a standalone native-like mobile app.
- **Cross-Browser Responsive Design**:
  - Virtual keyboard awareness (`interactive-widget=resizes-content`) so input fields and latest messages stay fully visible when typing on Android phones.
  - Safe-area insets (`env(safe-area-inset-bottom)`) for Android gesture bars and iPhone notches.
  - Mobile header with instant "+ New" conversation reset and slide-out **College Resources** drawer for quick access to official admissions, contacts, and campus websites.
  - 16px mobile input baseline to prevent unwanted browser zoom.
- **Voice Input & Speech Synthesis**:
  - Natural Indian English speech recognition on supported browsers (Android Chrome, Edge, Safari, Samsung Internet).
  - Clear, accessible hints for browsers without native Web Speech (Firefox).
  - Voice replies spoken aloud with native voice engine selection and user gesture priming.
- **College Knowledge Base, Map & Photo Gallery**: Covers SEACET programs, approved intakes, leadership, facilities, admissions and campus photos. Location questions include the campus address and an Open in Google Maps card. Fee answers distinguish published guidance from unavailable current amounts, and faculty answers distinguish the SEA Group-wide count from SEACET-only staffing figures.

---

## 🚀 24/7 Deployment on Netlify (Quick Start)

Deploying to Netlify requires no always-on server:

1. **Push to GitHub**:
   Push this project repository to your GitHub account:
   ```powershell
   git init
   git add .
   git commit -m "Deploy 24/7 SEACET assistant with feedback & short/deep responses"
   git remote add origin https://github.com/your-username/college-chatbot.git
   git push -u origin main
   ```

2. **Connect to Netlify**:
   - Go to [Netlify](https://app.netlify.com) and click **"Add new site"** &rarr; **"Import an existing project"**.
   - Select your GitHub repository.
   - Netlify automatically detects `netlify.toml`:
     - **Build command**: `python netlify_build.py`
     - **Publish directory**: `dist`
     - **Functions directory**: `netlify/functions`
   - Click **"Deploy site"**.

3. **Configure feedback delivery**:
   - In Netlify, add `FEEDBACK_EMAIL` with the destination inbox and `RESEND_API_KEY` with a Resend API key. Keep the API key secret and redeploy after saving it.
   - The default sender is `SEACET Assistant <onboarding@resend.dev>`. Resend's test sender can deliver only to the email address associated with the Resend account, so use the same address for that account and `FEEDBACK_EMAIL`.
   - For a production sender address, verify a domain you own with Resend and set `FEEDBACK_FROM` to an address on that domain.
   - Feedback is reported as successful only when Resend accepts the submission. If configuration or delivery fails, the form displays an error.

4. **Availability**:
   - The site deploys with Netlify Serverless Functions handling `/chat` and `/feedback`.
   - The client-side chat engine can answer supported questions when the network is unavailable; feedback requires a working connection and configured email delivery.
   - Your site URL (e.g. `https://your-site.netlify.app`) does not depend on your PC running.

---

## 💬 Feedback & Email Notifications

- Users can tap the floating **"⭐ Feedback"** button in the corner to submit a rating (1 to 5 stars) and a comment.
- Set `FEEDBACK_EMAIL` and `RESEND_API_KEY` in Netlify's secret settings; never put the Resend key in client-side code or commit it to the repository.
- With the default Resend test sender, the Resend account must use the same email address as `FEEDBACK_EMAIL`. To send from a custom address, verify its domain with Resend and configure `FEEDBACK_FROM`.
- The form displays a success message only after the backend confirms that Resend accepted the message; configuration and provider failures are shown to the user.

---

## 📱 Running on Android & Mobile Devices

1. Open your Netlify URL (or local Wi-Fi address `http://<your-pc-ip>:5050`) in **Chrome** or **Samsung Internet** on your Android device.
2. Tap the browser menu (`⋮`) and select **"Install app"** or **"Add to Home Screen"**.
3. Launch the app directly from your Android app drawer or home screen:
   - Runs in full-screen standalone mode with no browser URL bar.
   - Loads instantly using the offline service worker cache.
   - Features touch-optimized controls and Android keyboard resizing.

---

## 💻 Running Locally

1. Install Python 3 and project dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Start the local server:
   ```powershell
   python app.py
   ```
   *(or run `python "college chatbot\app.py"` or double-click `run.bat`)*

3. Open `http://127.0.0.1:5050` on your PC. To open on an Android phone on the same Wi-Fi, visit `http://<YOUR-PC-IP>:5050`.

---

## 🧪 Running Automated Tests

Run the test suite verifying API endpoints, chatbot responses, short vs deep replies, feedback dispatch, PWA manifest, and service worker routes:

```powershell
python -m unittest discover -s "college chatbot" -p "test_*.py"
```

To test the Netlify static and serverless build locally:
```powershell
python netlify_build.py
```
