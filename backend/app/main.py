from app.security import api_key_middleware
from fastapi import FastAPI
from app.database import engine, Base
from app.routers import projects
from app.routers import mail_drafts as mail_drafts_router
from app.routers import audit as audit_router
from app.routers import task as tasks_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Murshid OS API")

app.middleware("http")(api_key_middleware)

app.include_router(projects.router)
app.include_router(mail_drafts_router.router)
app.include_router(audit_router.router)
app.include_router(tasks_router.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Murshid OS API"}


from fastapi.responses import HTMLResponse
from fastapi.responses import HTMLResponse


@app.get("/ui", response_class=HTMLResponse)
def arabic_ui():
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>وكيل مرشد - لوحة التحكم</title>
  <style>
    body{font-family:sans-serif;background:#0f172a;color:#e2e8f0;margin:16px}
    .card{max-width:680px;margin:auto;background:#1e293b;padding:16px;border-radius:10px}
    button{padding:8px 12px;margin:4px;border:0;border-radius:6px;background:#2563eb;color:#fff;cursor:pointer}
    button.sec{background:#334155}
    input{padding:8px;border-radius:6px;border:1px solid #475569;background:#0f172a;color:#fff;width:70%}
    pre{background:#020617;padding:12px;border-radius:8px;overflow:auto;direction:ltr;text-align:left}
    table{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}
    th,td{border:1px solid #334155;padding:6px;text-align:right}
  </style>
</head>
<body>
  <div class="card">
    <h3>وكيل مرشد (Murshid Agent)</h3>
    <div>
      <button class="sec" onclick="checkAudit()">فحص الحالة الثلاثي</button>
      <button class="sec" onclick="loadProjects()">عرض المشاريع</button>
      <button class="sec" onclick="loadDrafts()">مسودات البريد</button>
      <a href="/docs" style="color:#93c5fd;margin-right:8px">Swagger</a>
    </div>
    <div style="margin-top:10px">
      <input id="projName" placeholder="اسم المشروع الجديد">
      <button onclick="addProject()">إضافة مشروع</button>
    </div>
    <table>
      <thead>
        <tr><th>الرقم</th><th>العنوان</th><th>الوصف</th><th>الحالة</th><th>الأولوية</th><th>المشروع</th><th>تاريخ الإنشاء</th></tr>
      </thead>
      <tbody id="tasksBody"></tbody>
    </table>
    <pre id="out">جاهز...</pre>
  </div>
  <script>
    const out = document.getElementById('out');
    const show = (v) => out.textContent = typeof v === 'string' ? v : JSON.stringify(v, null, 2);
    async function checkAudit(){
      try{ const r = await fetch('/audit/triple-check'); show(await r.json()); }
      catch(e){ show('ERR: ' + e.message); }
    }
    async function loadProjects(){
      try{ const r = await fetch('/projects/'); show(await r.json()); }
      catch(e){ show('ERR: ' + e.message); }
    }
    async function addProject(){
      const name = document.getElementById('projName').value.trim();
      if(!name) return show('أدخل اسم المشروع');
      try{
        const r = await fetch('/projects/', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name})});
        show({status:r.status, data:await r.json()});
      }catch(e){ show('ERR: ' + e.message); }
    }
    async function loadDrafts(){
      try{ const r = await fetch('/mail/drafts'); show(await r.json()); }
      catch(e){ show('ERR: ' + e.message); }
    }
    fetch('/tasks/').then(r=>r.ok?r.json():[]).then(rows=>{
      if(!Array.isArray(rows)) return;
      document.getElementById('tasksBody').innerHTML = rows.map(x=>
        `<tr><td>${x.id??''}</td><td>${x.title??''}</td><td>${x.description??''}</td><td>${x.status??''}</td><td>${x.priority??''}</td><td>${x.project_id??''}</td><td>${x.created_at??''}</td></tr>`
      ).join('');
    }).catch(()=>{});
  </script>
</body>
</html>"""
