from fastapi import FastAPI
from app.database import engine, Base
from app.routers import projects
from app.routers import mail_drafts as mail_drafts_router
from app.routers import audit as audit_router
from app.routers import task as tasks_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Murshid OS API")

app.include_router(projects.router)
app.include_router(mail_drafts_router.router)
app.include_router(audit_router.router)
app.include_router(tasks_router.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Murshid OS API"}


from fastapi.responses import HTMLResponse

@app.get("/ui", response_class=HTMLResponse)
def arabic_ui():
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>وكيل مرشد — الواجهة العربية</title>
  <style>
    body{font-family:system-ui,-apple-system,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:16px}
    .card{max-width:720px;margin:0 auto;background:#1e293b;border-radius:12px;padding:18px;border:1px solid #334155}
    h1{margin:0 0 8px;font-size:20px}
    p{color:#94a3b8;margin:0 0 14px;font-size:14px}
    .row{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
    input,button{padding:10px 12px;border-radius:8px;border:1px solid #475569;font-size:14px}
    input{flex:1;min-width:200px;background:#0f172a;color:#f8fafc}
    button{background:#2563eb;color:#fff;border:none;cursor:pointer}
    button.sec{background:#334155}
    pre{background:#020617;padding:12px;border-radius:8px;overflow:auto;direction:ltr;text-align:left;font-size:12px;max-height:320px}
  </style>
</head>
<body>
  <div class="card">
    <h1>وكيل مرشد (Murshid Agent)</h1>
    <p>واجهة تحكم عربية معزولة — تعمل محلياً على الجهاز</p>
    <div class="row">
      <button class="sec" onclick="callApi('/')">فحص الحالة (/)</button>
      <button class="sec" onclick="callApi('/projects')">عرض المشاريع</button>
      <a href="/docs" style="color:#93c5fd;align-self:center;margin-right:auto">Swagger</a>
    </div>
    <div class="row">
      <input id="pname" placeholder="اسم المشروع الجديد">
      <button onclick="createProject()">إضافة مشروع</button>
    </div>
    <pre id="out">جاهز...</pre>
  </div>
  <script>
    async function callApi(path){
      const r = await fetch(path);
      const t = await r.text();
      document.getElementById('out').textContent = r.status + "\n" + t;
    }
    async function createProject(){
      const name = document.getElementById('pname').value.trim();
      if(!name) return;
      const r = await fetch('/projects', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({name})
      });
      const t = await r.text();
      document.getElementById('out').textContent = r.status + "\n" + t;
    }
  </script>
</body>
</html>"""


from fastapi.responses import HTMLResponse
