# WebSocket Chat Server

A real-time chat server with WebSocket support for Replit and Render.com deployment.

## Features

- ✅ User registration & login
- ✅ Private messaging
- ✅ Group chats
- ✅ User presence (online/offline)
- ✅ Typing indicators
- ✅ Message delivery status
- ✅ Offline message delivery
- ✅ WebSocket support (works on Replit & Render.com)

## Files

- `server_websocket.py` - Main WebSocket server
- `client_websocket.py` - Python client for testing
- `requirements.txt` - Python dependencies
- `render.yaml` - Render.com deployment config

## Quick Start (Local)

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python server_websocket.py

# In another terminal, run client
python client_websocket.py
```

## Deployment

### Replit (Free Development)
1. Server automatically runs on port 5000
2. URL: `https://YOUR-REPL.replit.dev`

### Render.com (Free 24/7)
See `RENDER_DEPLOYMENT.md` for complete guide.

## Client Commands

```
/register <username>  - Register new user
/login <username>     - Login existing user
/list                 - List all users
/add_contact <user>   - Add user to contacts
/send <user> <msg>    - Send private message
/broadcast <msg>      - Broadcast to all
/create_group <name> <user1,user2> - Create group
/send_group <group> <msg> - Send group message
/status <text>        - Update status
/quit                 - Exit
```

## Server URL

Replace with your actual server URL in client:

**Replit:**
```python
WS_URL = "wss://YOUR-REPL.replit.dev/ws"
```

**Render.com:**
```python
WS_URL = "wss://your-app-name.onrender.com/ws"
```

## License

Free to use!
