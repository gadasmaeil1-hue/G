from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

# الصفحة الرئيسية
@app.route('/')
def home():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>DMN Bot Dashboard</title>
        <style>
            body { font-family: 'Arial', sans-serif; background-color: #1e1428; color: white; text-align: center; padding: 50px; }
            h1 { color: #a855f7; font-size: 50px; }
            p { font-size: 20px; color: #d1d5db; }
            .btn { background-color: #7e22ce; color: white; padding: 15px 30px; text-decoration: none; border-radius: 10px; font-size: 18px; font-weight: bold; transition: 0.3s; }
            .btn:hover { background-color: #9333ea; }
        </style>
    </head>
    <body>
        <h1>مرحباً بك في لوحة تحكم DMN</h1>
        <p>أهلاً بك في لوحة التحكم الخاصة ببوتك. من هنا يمكنك إدارة السيرفر بكل سهولة.</p>
        <br><br>
        <a href="/dashboard" class="btn">دخول لوحة التحكم</a>
    </body>
    </html>
    """
    return render_template_string(html)

# صفحة لوحة التحكم
@app.route('/dashboard')
def dashboard():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard</title>
        <style>
            body { font-family: 'Arial', sans-serif; background-color: #1e1428; color: white; text-align: center; padding: 50px; }
            h1 { color: #a855f7; }
            .card { background-color: #2d1f3d; padding: 20px; border-radius: 15px; display: inline-block; width: 200px; margin: 10px; border: 1px solid #a855f7; }
        </style>
    </head>
    <body>
        <h1>لوحة تحكم السيرفر</h1>
        <div class="card">
            <h2>الإحصائيات</h2>
            <p>الأعضاء: 1500</p>
        </div>
        <div class="card">
            <h2>الحماية</h2>
            <p>مفعلة ✅</p>
        </div>
        <br><br>
        <a href="/" style="color: #a855f7;">العودة للرئيسية</a>
    </body>
    </html>
    """
    return render_template_string(html)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
