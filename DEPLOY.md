# Deploy Chess Bot — Step-by-Step Walkthrough

This guide walks you through deploying both the backend (ML bot) and frontend so you can share a single link.

---

## Before You Start

- Sign up for [GitHub](https://github.com) (free)
- Sign up for [Render](https://render.com) (free)
- Sign up for [Vercel](https://vercel.com) (free)

---

## Part 1: Put Your Code on GitHub

### Step 1.1 — Create a new repository on GitHub

1. Go to [github.com](https://github.com) and log in
2. Click the **+** in the top-right → **New repository**
3. Name it `ChessBotBACMehta-` (or anything you like)
4. Choose **Public**
5. Do **not** check "Add a README"
6. Click **Create repository**

### Step 1.2 — Push your project to GitHub
   
Open Terminal and run these commands one by one:

```bash
cd "/Users/mehtaman/Desktop/Chess Bot/chess-bot"

git init

git add .

git commit -m "Initial commit"

git branch -M main

git remote add origin https://github.com/SenseiMeta/ChessBotBACMehta-.git

git push -u origin main
```

---

## Part 2: Deploy the Backend (Render)

### Step 2.1 — Create a new Web Service

1. Go to [dashboard.render.com](https://dashboard.render.com)
2. Click **New +** → **Web Service**
3. Connect your GitHub account if you haven’t already
4. Find **ChessBotBACMehta-** in the list and click **Connect**

### Step 2.2 — Configure the service

Fill in:

| Field | Value |
|-------|-------|
| **Name** | `ChessBotBACMehta` (or any name) |
| **Region** | Choose closest to you |
| **Root Directory** | Leave blank |
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn src.web.app:app --host 0.0.0.0 --port $PORT` |

Scroll down and click **Create Web Service**.

### Step 2.3 — Wait for deployment

- Render will build and deploy (typically 5–10 minutes)
- Watch the **Logs** tab for progress
- When it says **Your service is live**, the deployment is done

### Step 2.4 — Copy your backend URL

At the top of the page you’ll see something like:

`https://chessbotbacmehta-xxxx.onrender.com`

Copy this URL. You’ll use it for the frontend in Part 3.

---

## Part 3: Deploy the Frontend (Vercel)

### Step 3.1 — Deploy the project

Open Terminal and run:

```bash
cd "/Users/mehtaman/Desktop/Chess Bot/chess-bot/frontend"

npx vercel
```

### Step 3.2 — Follow the prompts

- **Set up and deploy?** → Yes (press Enter)
- **Which scope?** → Your account (press Enter)
- **Link to existing project?** → No (press Enter)
- **Project name?** → chess-bot-frontend (or press Enter for default)
- **Directory?** → ./ (press Enter)

Vercel will build and deploy. At the end you’ll see a URL like:

`https://chess-bot-frontend-xxx.vercel.app`

### Step 3.3 — Connect the frontend to the backend

1. Go to [vercel.com/dashboard](https://vercel.com/dashboard)
2. Click your **chess-bot-frontend** project
3. Click **Settings** → **Environment Variables**
4. Add a new variable:
   - **Key:** `NEXT_PUBLIC_BACKEND_URL`
   - **Value:** paste your Render URL (e.g. `https://chessbotbacmehta-xxxx.onrender.com`)
   - **Environment:** Production (checked)
5. Click **Save**

### Step 3.4 — Redeploy

1. Go to the **Deployments** tab
2. Click the **⋯** menu on the latest deployment
3. Click **Redeploy**
4. Confirm

---

## Part 4: Share the Link

Your app is live at the Vercel URL, for example:

`https://chess-bot-frontend-xxx.vercel.app`

Share that link. Anyone who opens it can play against the ML bot.

---

## Notes

- **Render free tier:** The backend sleeps after ~15 minutes of no traffic. The first request after that may take ~30 seconds.
- **ML mode:** The trained model is in your repo, so ML mode will work once both backend and frontend are deployed.
