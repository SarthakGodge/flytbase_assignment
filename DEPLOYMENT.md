# Windows Setup and Public Deployment Checklist

## A. Start the app locally

1. Install Python 3.10 or newer and Git.
2. Extract the ZIP archive into a folder, for example `C:\FlytBase\drone-security-agent`.
3. Open the folder in File Explorer.
4. Double-click `run_windows.bat`. It creates `.venv`, installs packages from `requirements.txt`, and runs Streamlit.
5. Open `http://localhost:8501` if the browser does not open automatically.
6. Run the sample scenario and verify the dashboard pages before you deploy.

Alternative PowerShell commands (run from the project folder):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## B. Run tests

```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

Expected current result: **12 tests passed**.

## C. Push the project to GitHub

Create an empty GitHub repository in your own account. Do not include a virtual environment or the generated SQLite database.

```powershell
git init
git add .
git commit -m "Build drone security analyst prototype"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repository>.git
git push -u origin main
```

Replace the URL placeholder with your actual repository URL. If Git asks for identity, configure your Git username and email. Do not commit API keys, passwords or private data.

## D. Deploy on Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud using the GitHub account that owns the repository.
2. Choose **Create app** / **Deploy an app**.
3. Select your GitHub repository and the `main` branch.
4. Set the main file path to `app.py` (the file is at the repository root).
5. Deploy.
6. Wait for the build to finish and open the provided public URL.
7. Test the app in an incognito window. Check the Overview, Frame Explorer, Event Logs, Security Alerts and Ask the Agent pages.
8. Keep the public app accessible until the assignment is reviewed.

If the app is stored in a subfolder of a larger repository, set the main file path to `<folder>/app.py` and ensure `requirements.txt` is also discoverable for that deployment.

## E. Complete the three required submission links

- **Deployed application:** paste the public Streamlit URL, not the GitHub URL.
- **Report:** upload `reports/technical_report.pdf` to Google Drive and set general access to **Anyone with the link - Viewer**, or use the portal's accepted document sharing method.
- **Video:** record a narrated 5-8 minute screen walkthrough using `reports/walkthrough_script.md`; upload it to Google Drive, unlisted YouTube or Loom and set viewer access appropriately.

Replace placeholders in `reports/technical_report.md` with your actual candidate name, report date and deployed URL, then regenerate the PDF with `python reports/build_report.py`.

## F. Final test from an evaluator's point of view

- Open each link from a private/incognito browser window.
- Make sure the deployed app does not require your local machine to be running.
- Ensure the report is not access-restricted.
- Ensure the video has clear voiceover and is 5-8 minutes.
- Do not claim raw-video detection or live-drone integration; this version uses text-described simulated frames and telemetry.
