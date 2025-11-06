import asyncio
import json
import time
from datetime import datetime
from aiohttp import web
import aiohttp

PORT = 5000  # WebSocket ke liye port 5000

clients = {}  # ws: {username, presence, status, last_seen, contacts:set()}
offline_msgs = {}  # username: [msgs]
groups = {}  # group_name: {"admin":username, "members":set(), "messages":{msg_id:msg}}
messages = {}  # msg_id: {from, to, body, type, seen:set()}


async def send_json(ws, obj):
    """Send JSON message to WebSocket client"""
    await ws.send_str(json.dumps(obj))


async def broadcast(obj, exclude=None):
    """Broadcast message to all online clients"""
    for ws in clients:
        if ws != exclude and clients[ws]["presence"] == "online":
            try:
                await send_json(ws, obj)
            except:
                pass


async def deliver_offline(username):
    """Deliver offline messages to user"""
    msgs = offline_msgs.pop(username, [])
    for ws, c in clients.items():
        if c["username"] == username and c["presence"] == "online":
            for msg in msgs:
                try:
                    await send_json(ws, msg)
                except:
                    pass


async def websocket_handler(request):
    """Handle WebSocket connections"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    # Initialize client
    clients[ws] = {
        "username": None,
        "presence": "offline",
        "status": "",
        "last_seen": time.time(),
        "contacts": set()
    }

    addr = request.remote
    print(f"[+] New WebSocket connection from {addr}")

    try:
        async for msg in ws:
            if msg.type == aiohttp.WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                except:
                    await send_json(ws, {"type": "error", "message": "Invalid JSON"})
                    continue

                typ = data.get("type")
                user = clients[ws]["username"]

                # REGISTER / LOGIN
                if typ in ["register", "login"]:
                    username = data.get("username")
                    clients[ws]["username"] = username
                    clients[ws]["presence"] = "online"
                    clients[ws]["last_seen"] = time.time()
                    print(f"[DEBUG] {typ}: {username}")
                    await send_json(ws, {
                        "type": "message",
                        "from": "server",
                        "body": f"{typ}ed as {username}",
                        "id": "0"
                    })
                    await deliver_offline(username)
                    await broadcast({
                        "type": "presence",
                        "username": username,
                        "presence": "online"
                    }, exclude=ws)

                # LOGOUT
                elif typ == "logout":
                    clients[ws]["presence"] = "offline"
                    clients[ws]["last_seen"] = time.time()
                    await broadcast({
                        "type": "presence",
                        "username": user,
                        "presence": "offline"
                    })
                    await send_json(ws, {
                        "type": "message",
                        "from": "server",
                        "body": "Logged out",
                        "id": "0"
                    })

                # ADD CONTACT
                elif typ == "add_contact":
                    target = data.get("username")
                    clients[ws]["contacts"].add(target)
                    await send_json(ws, {
                        "type": "message",
                        "from": "server",
                        "body": f"Added {target} to contacts",
                        "id": "0"
                    })

                # SWITCH
                elif typ == "switch":
                    target_user = data.get("username")
                    online_users = [c["username"] for c in clients.values() if c["presence"] == "online"]
                    if target_user in online_users:
                        clients[ws]["username"] = target_user
                        await send_json(ws, {
                            "type": "message",
                            "from": "server",
                            "body": f"Switched to {target_user}",
                            "id": "0"
                        })
                    else:
                        await send_json(ws, {"type": "error", "message": "User not online"})

                # LIST
                elif typ == "list":
                    users_list = [
                        {
                            "username": c["username"],
                            "presence": c["presence"],
                            "status": c.get("status", "")
                        }
                        for c in clients.values()
                        if c["username"] is not None
                    ]
                    await send_json(ws, {"type": "list", "users": users_list})

                # STATUS
                elif typ == "status":
                    clients[ws]["status"] = data.get("status", "")
                    await broadcast({
                        "type": "status_update",
                        "username": user,
                        "status": data.get("status", "")
                    })

                # LAST SEEN
                elif typ == "last_seen":
                    target = data.get("username")
                    ts = None
                    for c in clients.values():
                        if c["username"] == target:
                            ts = c.get("last_seen", time.time())
                            break
                    if ts:
                        await send_json(ws, {
                            "type": "last_seen",
                            "username": target,
                            "last_seen": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
                        })
                    else:
                        await send_json(ws, {"type": "error", "message": "User not found"})

                # TYPING
                elif typ == "typing":
                    target = data.get("username")
                    for w, c in clients.items():
                        if c["username"] == target and c["presence"] == "online":
                            await send_json(w, {"type": "typing", "from": user})
                            break

                # SEND PRIVATE MESSAGE
                elif typ == "send":
                    to_user = data.get("to")
                    mid = data.get("id")
                    body = data.get("body")
                    if to_user not in clients[ws]["contacts"]:
                        await send_json(ws, {"type": "error", "message": "User not in contacts"})
                        continue
                    messages[mid] = {"from": user, "to": to_user, "body": body, "type": "private", "seen": set()}
                    delivered = False
                    for w, c in clients.items():
                        if c["username"] == to_user and c["presence"] == "online":
                            await send_json(w, {"type": "message", "from": user, "body": body, "id": mid})
                            await send_json(ws, {"type": "delivered", "to": to_user, "id": mid})
                            delivered = True
                            break
                    if not delivered:
                        offline_msgs.setdefault(to_user, []).append({
                            "type": "message",
                            "from": user,
                            "body": body,
                            "id": mid
                        })

                # BROADCAST
                elif typ == "broadcast":
                    body = data.get("body")
                    mid = data.get("id")
                    for w in clients:
                        if clients[w]["presence"] == "online" and w != ws:
                            await send_json(w, {"type": "message", "from": user, "body": body, "id": mid})

                # CREATE GROUP
                elif typ == "create_group":
                    name = data.get("name")
                    members = set(data.get("members", []))
                    members.add(user)
                    groups[name] = {"admin": user, "members": members, "messages": {}}
                    await send_json(ws, {"type": "group_created", "name": name, "members": list(members)})

                # GROUP OPERATIONS
                elif typ == "addtogroup":
                    g = data.get("group")
                    new_user = data.get("username")
                    if groups.get(g) and groups[g]["admin"] == user:
                        groups[g]["members"].add(new_user)
                        await send_json(ws, {
                            "type": "message",
                            "from": "server",
                            "body": f"Added {new_user} to {g}",
                            "id": "0"
                        })

                elif typ == "removefromgroup":
                    g = data.get("group")
                    rem_user = data.get("username")
                    if groups.get(g) and groups[g]["admin"] == user and rem_user in groups[g]["members"]:
                        groups[g]["members"].remove(rem_user)

                elif typ == "transfer_group_admin":
                    g = data.get("group")
                    new_admin = data.get("new_admin")
                    if groups.get(g) and groups[g]["admin"] == user:
                        groups[g]["admin"] = new_admin

                # SEND GROUP MESSAGE
                elif typ == "send_group":
                    gname = data.get("group")
                    body = data.get("body")
                    mid = data.get("id")
                    if gname not in groups or user not in groups[gname]["members"]:
                        await send_json(ws, {"type": "error", "message": "Not in group"})
                        continue
                    groups[gname]["messages"][mid] = {"from": user, "body": body, "seen": set()}
                    for w, c in clients.items():
                        if c["username"] in groups[gname]["members"] and c["presence"] == "online" and c[
                            "username"] != user:
                            await send_json(w, {
                                "type": "group_message",
                                "group": gname,
                                "from": user,
                                "body": body,
                                "id": mid
                            })
                    await send_json(ws, {"type": "delivered", "to": gname, "id": mid})

                # MESSAGE EDIT / DELETE
                elif typ == "edit":
                    mid = data.get("id")
                    new_body = data.get("body")
                    if mid in messages and messages[mid]["from"] == user:
                        messages[mid]["body"] = new_body
                        await send_json(ws, {"type": "edited", "id": mid, "body": new_body})

                elif typ == "delete":
                    mid = data.get("id")
                    if mid in messages and messages[mid]["from"] == user:
                        messages.pop(mid)
                        await send_json(ws, {"type": "deleted", "id": mid})

                else:
                    await send_json(ws, {"type": "error", "message": "Unknown command"})

            elif msg.type == aiohttp.WSMsgType.ERROR:
                print(f'[!] WebSocket error: {ws.exception()}')

    except Exception as e:
        print(f"[!] Error: {e}")

    finally:
        # Cleanup
        user = clients[ws].get("username")
        if user:
            await broadcast({
                "type": "presence",
                "username": user,
                "presence": "offline"
            }, exclude=ws)
        clients.pop(ws, None)
        print(f"[!] Connection closed for {user or 'unknown'}")

    return ws


async def index_handler(request):
    """Simple index page"""
    html = """
    <html>
    <head><title>Chat Server</title></head>
    <body>
        <h1>WebSocket Chat Server</h1>
        <p>Server is running! Connect via WebSocket to /ws</p>
        <p>WebSocket URL: ws://""" + request.host + """/ws</p>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')


async def init_app():
    """Initialize web application"""
    app = web.Application()
    app.router.add_get('/', index_handler)
    app.router.add_get('/ws', websocket_handler)
    return app


if __name__ == '__main__':
    print(f"[+] Starting WebSocket Chat Server on port {PORT}...")
    app = init_app()
    web.run_app(app, host='0.0.0.0', port=PORT)
