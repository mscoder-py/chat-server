# Render.com Deployment Guide (Free 24/7 Server)

## Step-by-Step Instructions

### 1️⃣ GitHub Account Setup

1. **GitHub par account banayein** (agar nahi hai): https://github.com
2. Login karein

### 2️⃣ Code Upload to GitHub

#### Option A: Via GitHub Website (Easy)
1. GitHub par jaayein: https://github.com/new
2. Repository name: `chat-server` (ya koi bhi naam)
3. **Public** select karein
4. Click **Create repository**
5. Click **uploading an existing file**
6. Upload karein yeh files:
   - `server_websocket.py`
   - `requirements.txt`
   - `render.yaml`
7. Click **Commit changes**

#### Option B: Via Git Commands (Advanced)
```bash
git init
git add server_websocket.py requirements.txt render.yaml
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/chat-server.git
git push -u origin main
```

### 3️⃣ Render.com Setup

1. **Render.com par jaayein**: https://render.com
2. **Sign Up** with GitHub account
3. GitHub se login karein (auto-connect ho jayega)

### 4️⃣ Deploy Server

1. Dashboard par click **New +** → **Web Service**
2. **Connect repository**: Apna `chat-server` repo select karein
3. Settings fill karein:
   - **Name**: `my-chat-server` (ya koi unique naam)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python server_websocket.py`
   - **Plan**: **Free** select karein ✅
4. Click **Create Web Service**

### 5️⃣ Wait for Deployment

- Build hone mein 2-3 minutes lagenge
- **Live** dikhe toh deployment successful! ✅

### 6️⃣ Get Your URL

1. Deployment complete hone ke baad **URL** milega:
   ```
   https://my-chat-server-xxxx.onrender.com
   ```
2. WebSocket URL:
   ```
   wss://my-chat-server-xxxx.onrender.com/ws
   ```

### 7️⃣ Update Client

Apne client code mein URL update karein:

```python
WS_URL = "wss://my-chat-server-xxxx.onrender.com/ws"
```

---

## ✅ Features (Free Plan):

- ✅ **24/7 uptime** (hamesha on)
- ✅ **750 hours/month** (31 days = 744 hours - enough!)
- ✅ **Auto-sleep** after 15 min inactivity
- ✅ **Auto-wake** on new connection
- ✅ **SSL/HTTPS** included (secure)
- ✅ No credit card required

## 🔧 Important Notes:

1. **Auto-sleep**: 15 minutes mein koi request nahi aaye toh server sleep mode mein chala jayega
2. **Auto-wake**: Jab koi connect karega, automatically wake up hoga (5-10 seconds delay)
3. **Logs**: Render dashboard mein live logs dekh sakte hain

## 📱 Test Your Server:

Browser mein jaayein:
```
https://my-chat-server-xxxx.onrender.com
```

Agar "WebSocket Chat Server" dikhe, server working hai! ✅

---

## ⚠️ Troubleshooting:

**Build failed?**
- Check logs in Render dashboard
- Ensure `requirements.txt` file uploaded hai

**Server not responding?**
- Wait 10 seconds (auto-wake ho raha hoga)
- Check Render logs for errors

**Need help?**
- Render docs: https://render.com/docs
- Free support available

---

## 🎉 Done!

Aapka server ab **free 24/7** chal raha hai! Enjoy! 🚀
