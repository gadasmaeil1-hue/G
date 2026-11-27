from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
import requests
from urllib.parse import quote
import motor.motor_asyncio
from bson.objectid import ObjectId

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="DMN_SUPER_SECRET_KEY_99")

# ==========================================
# ⚠️ إعدادات مهمة
# ==========================================
CLIENT_ID = "1574823455298162718" 
CLIENT_SECRET = "viYQs9mlhr9YJDpWrAsr5pUqhiXjdvu-" 
REDIRECT_URI = "https://g-1-69oi.onrender.com/callback"

DISCORD_API = "https://discord.com/api"

# ⚠️ ضع رابط قاعدة بيانات MongoDB هنا (من موقع MongoDB Atlas)
MONGO_URI = "mongodb+srv://gadasmaeil1_db_user:czbPtIB0alk6C27X@cluster0.ddlshb0.mongodb.net/?retryWrites=true&w=majority"
# الاتصال بقاعدة البيانات
client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client['dmn_bot_db']
auto_replies_col = db['auto_replies']

# ==========================================
# التصميم (HTML/CSS) - نسخة مطورة شبيهة بـ Nova
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DMN Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Cairo', sans-serif; }}
        body {{ background: #0f0a17; color: white; min-height: 100vh; background-image: radial-gradient(circle at top right, #2a1642 0%, #0f0a17 100%); }}
        .navbar {{ background: rgba(30, 20, 40, 0.8); padding: 15px 30px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #a855f7; }}
        .navbar h1 {{ color: #a855f7; font-size: 20px; }}
        .container {{ max-width: 900px; margin: 30px auto; padding: 0 20px; }}
        .btn {{ background: #5865F2; color: white; padding: 10px 20px; border-radius: 8px; text-decoration: none; font-weight: bold; display: inline-block; border: none; cursor: pointer; }}
        .btn:hover {{ background: #4752c4; }}
        .card {{ background: #1e1428; border: 1px solid #4c1d95; border-radius: 15px; padding: 20px; margin-bottom: 20px; }}
        .input-group {{ margin-bottom: 15px; }}
        .input-group label {{ display: block; margin-bottom: 5px; color: #d1d5db; }}
        .input-group input, .input-group textarea {{ width: 100%; padding: 10px; border-radius: 8px; border: 1px solid #4c1d95; background: #0f0a17; color: white; outline: none; }}
        .btn-green {{ background: #10b981; }}
        .reply-item {{ background: #2d1f3d; padding: 15px; border-radius: 10px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
    </style>
</head>
<body>
    <div class="navbar">
        <h1>DMN Dashboard</h1>
        <div>{nav_content}</div>
    </div>
    <div class="container">
        {content}
    </div>
</body>
</html>
"""

# ==========================================
# 1. الصفحة الرئيسية
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    if "user" in request.session:
        return RedirectResponse("/dashboard")
    
    login_url = f"{DISCORD_API}/oauth2/authorize?client_id={CLIENT_ID}&redirect_uri={quote(REDIRECT_URI)}&response_type=code&scope=identify%20guilds"
    content = f"""
    <div style="text-align: center; margin-top: 100px;">
        <h2 style="color: #a855f7; margin-bottom: 20px;">مرحباً بك في لوحة تحكم DMN</h2>
        <a href="{login_url}" class="btn">تسجيل الدخول بديسكورد</a>
    </div>
    """
    return HTML_TEMPLATE.format(nav_content="", content=content)

# ==========================================
# 2. Callback الدخول
# ==========================================
@app.get("/callback")
async def callback(request: Request, code: str):
    data = {
        "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT_URI
    }
    r = requests.post(f"{DISCORD_API}/oauth2/token", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    
    if r.status_code != 200: return HTMLResponse("حدث خطأ.")
        
    token = r.json()["access_token"]
    user = requests.get(f"{DISCORD_API}/users/@me", headers={"Authorization": f"Bearer {token}"}).json()
    
    request.session["user"] = {"username": user["username"], "avatar": f"https://cdn.discordapp.com/avatars/{user['id']}/{user['avatar']}.png?size=128"}
    request.session["token"] = token
    return RedirectResponse("/dashboard")

# ==========================================
# 3. لوحة التحكم
# ==========================================
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    if "user" not in request.session: return RedirectResponse("/")
    
    user = request.session["user"]
    guilds = requests.get(f"{DISCORD_API}/users/@me/guilds", headers={"Authorization": f"Bearer {request.session['token']}"}).json()
    admin_guilds = [g for g in guilds if (int(g["permissions"]) & 0x8) == 0x8]
    
    content = f"<h2>مرحباً، {user['username']}</h2><br><h3>اختر سيرفر:</h3><div style='display:grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap:15px; margin-top:20px;'>"
    
    for g in admin_guilds:
        icon = f"https://cdn.discordapp.com/icons/{g['id']}/{g['icon']}.png?size=128" if g['icon'] else "https://cdn.discordapp.com/embed/avatars/0.png"
        content += f"""
        <div class="card" style="text-align:center;">
            <img src="{icon}" style="width:80px; height:80px; border-radius:50%; margin-bottom:10px;">
            <h4>{g['name']}</h4>
            <a href="/manage/{g['id']}" class="btn" style="margin-top:10px;">إدارة</a>
        </div>
        """
    content += "</div>"
    return HTML_TEMPLATE.format(nav_content='<a href="/logout" style="color:#ef4444;">خروج</a>', content=content)

# ==========================================
# 4. صفحة إدارة السيرفر (الردود التلقائية)
# ==========================================
@app.get("/manage/{guild_id}", response_class=HTMLResponse)
async def manage(request: Request, guild_id: str):
    if "user" not in request.session: return RedirectResponse("/")
    
    # جلب الردود من قاعدة البيانات
    replies_cursor = auto_replies_col.find({"guild_id": guild_id})
    replies = await replies_cursor.to_list(length=100)
    
    replies_html = ""
    for r in replies:
        replies_html += f"""
        <div class="reply-item">
            <div>
                <strong>الكلمة:</strong> {r['trigger']} <br>
                <strong>الرد:</strong> {r['response']}
            </div>
            <a href="/delete_reply/{guild_id}/{r['_id']}" class="btn" style="background:#ef4444; padding:5px 10px;">حذف</a>
        </div>
        """
        
    content = f"""
    <h2 style="color:#a855f7; margin-bottom:20px;">إعدادات السيرفر</h2>
    
    <div class="card">
        <h3>إضافة رد تلقائي جديد</h3>
        <form action="/add_reply/{guild_id}" method="POST">
            <div class="input-group">
                <label>الكلمة المحفزة (Trigger):</label>
                <input type="text" name="trigger" required placeholder="مثال: مرحبا">
            </div>
            <div class="input-group">
                <label>الرد:</label>
                <textarea name="response" required rows="3" placeholder="أهلاً بك في السيرفر!"></textarea>
            </div>
            <button type="submit" class="btn btn-green">إنشاء رد</button>
        </form>
    </div>

    <h3 style="margin-bottom:15px;">الردود الحالية:</h3>
    {replies_html if replies_html else "<p>لا توجد ردود تلقائية بعد.</p>"}
    
    <br><a href="/dashboard" style="color:#a855f7;">← عودة</a>
    """
    return HTML_TEMPLATE.format(nav_content='<a href="/logout" style="color:#ef4444;">خروج</a>', content=content)

@app.post("/add_reply/{guild_id}")
async def add_reply(request: Request, guild_id: str, trigger: str = Form(...), response: str = Form(...)):
    if "user" not in request.session: return RedirectResponse("/")
    
    # إضافة الرد لقاعدة البيانات
    await auto_replies_col.update_one(
        {"guild_id": guild_id, "trigger": trigger.lower()},
        {"$set": {"response": response}},
        upsert=True
    )
    return RedirectResponse(f"/manage/{guild_id}", status_code=303)

@app.get("/delete_reply/{guild_id}/{reply_id}")
async def delete_reply(request: Request, guild_id: str, reply_id: str):
    if "user" not in request.session: return RedirectResponse("/")
    
    await auto_replies_col.delete_one({"_id": ObjectId(reply_id)})
    return RedirectResponse(f"/manage/{guild_id}", status_code=303)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")
