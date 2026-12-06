# Deployment and maintenance
Demo: run locally with run_windows.bat or run_mac_linux.sh. The first run needs internet to install packages.
Public hosting (not done): HTTPS, SECRET_KEY, SESSION_COOKIE_SECURE=True, one gunicorn worker or Redis rate limiting,
stricter login limit, ProxyFix if behind a proxy, persistent storage, backups, privacy notice.
env.example lists variables. The app does not read .env files by itself: set them in your terminal or host.
Maintenance: review reports, add verified examples by hand, retrain, compare on a fixed real test set,
set a deletion period for reports, rotate keys.

## Deploying on Render (free, untested by the author)
1. Push this folder to GitHub (`.gitignore` already excludes keys, databases and the model).
2. Render > New > Blueprint (or Web Service) > connect the repository; render.yaml sets everything.
3. In Render, set ADMIN_PASSWORD. Add CAIMEX_BASE_URL, CAIMEX_API_KEY, CAIMEX_MODEL only when you have the official details.
4. Deploy, open the link, test /, /check, /privacy, and /admin.
Notes: the free plan sleeps when idle (open the link a few minutes before judging) and its disk resets, so stats and reports are lost on restart.
BEHIND_PROXY=1 and SECURE_COOKIES=1 are for hosts with HTTPS and a trusted proxy only. Never set BEHIND_PROXY=1 on your laptop.
