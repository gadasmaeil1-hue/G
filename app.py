from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
import requests

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="DMN_SUPER_SECRET_KEY_99")

# ==========================================
# ⚠️ ضع بياناتك هنا
# ==========================================
CLIENT_ID = "1574823455298162718" 
CLIENT_SECRET = "viYQs9mlhr9YJDpWrAsr5pUqhiXjdvu-" 
# ⚠️ غير هذا الرابط لرابط Render بعد ما تنشئه
REDIRECT_URI = "https://dmn-dashboard.onrender.com/callback" 

DISCORD_API = "https://discord.com/api"

# ==========================================
# تصميم الموقع (HTML/CSS)
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DMN Dashboard | لوحة التحكم</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Cairo', sans-serif; }}
        body {{ background: #0f0a17; color: white; min-height: 100vh; background-image: radial-gradient(circle at top right, #2a1642 0%, #0f0a17 100%); }}
        .navbar {{ background: rgba(30, 20, 40, 0.8); padding: 20px 50px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #a855f7; backdrop-filter: blur(10px); }}
        .navbar h1 {{ color: #a855f7; font-size: 24px; font-weight: 900; }}
        .container {{ max-width: 1200px; margin: 40px auto; padding: 0 20px; }}
        
        .login-box {{ text-align: center; margin-top: 100px; }}
        .btn {{ background: #5865F2; color: white; padding: 15px 40px; border-radius: 10px; text-decoration: none; font-size: 18px; font-weight: bold; display: inline-block; transition: 0.3s; border: none; cursor: pointer; }}
        .btn:hover {{ background: #4752c4; transform: scale(1.05); box-shadow: 0 10px 20px rgba(88, 101, 242, 0.4); }}
        
        .guilds-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 25px; margin-top: 30px; }}
        .guild-card {{ background: rgba(45, 31, 61, 0.6); border: 1px solid #a855f7; border-radius: 20px; padding: 30px; text-align: center; transition: 0.3s; backdrop-filter: blur(5px); position: relative; overflow: hidden; }}
        .guild-card:hover {{ transform: translateY(-10px); box-shadow: 0 15px 30px rgba(168, 85, 247, 0.3); border-color: #d8b4fe; }}
        .guild-icon {{ width: 100px; height: 100px; border-radius: 50%; border: 3px solid #a855f7; margin-bottom: 15px; object-fit: cover; }}
        .guild-name {{ font-size: 20px; font-weight: bold; margin-bottom: 20px; color: #e9d5ff; }}
        .btn-manage {{ background: #7e22ce; color: white; padding: 10px 30px; border-radius: 8px; text-decoration: none; font-weight: bold; display: inline-block; transition: 0.3s; }}
        .btn-manage:hover {{ background: #9333ea; }}
        
        .user-header {{ display: flex; align-items: center; gap: 15px; margin-bottom: 40px; background: rgba(45, 31, 61, 0.4); padding: 20px; border-radius: 15px; border: 1px solid #4c1d95; }}
        .user-avatar {{ width: 70px; height: 70px; border-radius: 50%; border: 2px solid #a855f7; }}
        
        .features-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; margin-top: 20px; }}
        .feature-box {{ background: rgba(45, 31, 61, 0.6); border: 1px solid #4c1d95; padding: 25px; border-radius: 15px; text-align: center; }}
        .feature-box h3 {{ color: #d8b4fe; margin-bottom: 10px; }}
        .status-on {{ color: #10b981; font-weight: bold; }}
        .status-off {{ color: #ef4444; font-weight: bold; }}
        .toggle-btn {{ background: #4c1d95; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; margin-top: 15px; transition: 0.3s; }}
        .toggle-btn:hover {{ background: #7e22ce; }}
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
# 1. الصفحة الرئيسية (تسجيل الدخول)
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    if "user" in request.session:
        return RedirectResponse("/dashboard")
    
    login_url = f"{DISCORD_API}/oauth2/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code&scope=identify%20guilds"
    
    content = f"""
    <div class="login-box">
        <h2 style="color: #a855f7; font-size: 40px; margin-bottom: 20px;">مرحباً بك في لوحة تحكم DMN</h2>
        <p style="color: #d1d5db; margin-bottom: 30px;">الرجاء تسجيل الدخول للوصول إلى سيرفراتك والتحكم بالبوت</p>
        <a href="{login_url}" class="btn">تسجيل الدخول بديسكورد</a>
    </div>
    """
    nav = '<span style="color: #d1d5db;">الرجاء تسجيل الدخول</span>'
    return HTML_TEMPLATE.format(nav_content=nav, content=content)

# ==========================================
# 2. استقبال كود الدخول (Callback)
# ==========================================
@app.get("/callback")
async def callback(request: Request, code: str):
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    r = requests.post(f"{DISCORD_API}/oauth2/token", data=data, headers=headers)
    
    if r.status_code != 200:
        return HTML_TEMPLATE.format(nav_content="", content="<h2 style='text-align:center;'>حدث خطأ أثناء تسجيل الدخول.</h2>")
        
    token = r.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    
    user = requests.get(f"{DISCORD_API}/users/@me", headers=auth_headers).json()
    
    request.session["user"] = {
        "username": user["username"],
        "avatar": f"https://cdn.discordapp.com/avatars/{user['id']}/{user['avatar']}.png?size=128"
    }
    request.session["token"] = token
    
    return RedirectResponse("/dashboard")

# ==========================================
# 3. لوحة التحكم (عرض السيرفرات)
# ==========================================
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    if "user" not in request.session:
        return RedirectResponse("/")
        
    user = request.session["user"]
    token = request.session["token"]
    
    guilds = requests.get(f"{DISCORD_API}/users/@me/guilds", headers={"Authorization": f"Bearer {token}"}).json()
    
    # عرض السيرفرات التي يملك فيها العضو صلاحية "Administrator" (رقم 8)
    admin_guilds = [g for g in guilds if (int(g["permissions"]) & 0x8) == 0x8]
    
    content = f"""
    <div class="user-header">
        <img src="{user['avatar']}" class="user-avatar">
        <h2>مرحباً، {user['username']}</h2>
    </div>
    <h3 style="color: #a855f7;">اختر سيرفراً لإدارته:</h3>
    <div class="guilds-grid">
    """
    
    if not admin_guilds:
        content += "<p style='color:#ef4444;'>لا يوجد لديك سيرفرات تملك فيها صلاحية الإدارة (Administrator).</p>"
    
    for g in admin_guilds:
        icon = f"https://cdn.discordapp.com/icons/{g['id']}/{g['icon']}.png?size=128" if g['icon'] else "https://cdn.discordapp.com/embed/avatars/0.png"
        content += f"""
        <div class="guild-card">
            <img src="{icon}" class="guild-icon">
            <div class="guild-name">{g['name']}</div>
            <a href="/manage/{g['id']}" class="btn-manage">إدارة السيرفر</a>
        </div>
        """
        
    content += "</div>"
    
    nav = f'<a href="/logout" style="color:#ef4444; text-decoration:none; font-weight:bold;">تسجيل خروج</a>'
    return HTML_TEMPLATE.format(nav_content=nav, content=content)

# ==========================================
# 4. صفحة إدارة السيرفر (المميزات)
# ==========================================
@app.get("/manage/{guild_id}", response_class=HTMLResponse)
async def manage(request: Request, guild_id: str):
    if "user" not in request.session:
        return RedirectResponse("/")
        
    content = f"""
    <h2 style="color: #a855f7; margin-bottom: 30px;">إدارة السيرفر</h2>
    <div class="features-grid">
        <div class="feature-box">
            <h3>نظام التذاكر</h3>
            <p>حالة النظام: <span class="status-on">مفعل ✅</span></p>
            <button class="toggle-btn">تعطيل</button>
        </div>
        <div class="feature-box">
            <h3>نظام الحماية</h3>
            <p>حالة النظام: <span class="status-on">مفعل ✅</span></p>
            <button class="toggle-btn">تعطيل</button>
        </div>
        <div class="feature-box">
            <h3>الردود التلقائية</h3>
            <p>حالة النظام: <span class="status-off">معطل ❌</span></p>
            <button class="toggle-btn" style="background:#10b981;">تفعيل</button>
        </div>
        <div class="feature-box">
            <h3>نظام السحوبات</h3>
            <p>حالة النظام: <span class="status-on">مفعل ✅</span></p>
            <button class="toggle-btn">تعطيل</button>
        </div>
    </div>
    <br><br>
    <a href="/dashboard" style="color: #a855f7;">← العودة للسيرفرات</a>
    """
    nav = f'<a href="/logout" style="color:#ef4444; text-decoration:none; font-weight:bold;">تسجيل خروج</a>'
    return HTML_TEMPLATE.format(nav_content=nav, content=content)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")
