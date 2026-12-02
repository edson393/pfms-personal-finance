# PFMS Frontend

Beautiful single-page application for the Personal Finance Management System.

## How to use

### Offline Demo Mode (no backend required)
Just open `index.html` in Chrome / Edge.

### Connected Mode (with Backend)
1. Start the backend:
   ```bash
   cd ../backend
   .venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```
2. Open `login.html` → Create account or Sign in
3. You will be redirected to the main app using real data.

## Files

| File | Purpose |
|------|---------|
| `index.html` | Main application |
| `login.html` | Authentication |
| `js/api.js` | Backend API client |
| `js/config.js` | Configuration |
| `js/app.js` | Application logic |
| `js/data.js` | Demo data + localStorage |
| `js/i18n.js` | English / Kiswahili |
| `css/styles.css` | Design system |

## Switching modes

In the browser console you can run:

```js
PFMS_CONFIG.setUseBackend(true)   // force backend mode
PFMS_CONFIG.setUseBackend(false)  // force offline mode
location.reload()
```
