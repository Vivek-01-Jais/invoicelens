# InvoiceLens — Setup & Tools From Scratch

> Ek hi doc jo samjhata hai: **ye tool kya hai, is project me kya karta hai,
> duniya me kahan use hota hai, kaise install karein, kaise check karein.**
> Sab commands Windows PowerShell ke liye hain. Anaconda Python ka path:
> `C:\Users\intel\anaconda3\python.exe`
>
> Observable versions verified 2026-12-12 (F41). Har section me pehle simple explanation, phir command.

---

## 0. Kaise padhein

Har tool ke liye 5 cheezein hain:

1. **Kya hai** — simple bhasha me
2. **Is project me kaam** — hum usse kyun use kar rahe hain
3. **Kahan use hota hai** — real duniya / industry
4. **Install (CMD)** — terminal command
5. **Verify** — command jo batae ki sahi chal gaya ya nahi

---

## 1. Python + Anaconda

**Kya hai:** Python programming language; Anaconda = Python + data libraries ka **ready-made box**.
**Is project me:** poora backend (FastAPI, OCR pipeline, ML) Python me hai.
**Kahan use:** data science, automation, APIs, scripting.
**Install (manual/GUI):** https://www.anaconda.com/download → installer run karein.
**Verify:**
```powershell
& "C:\Users\intel\anaconda3\python.exe" --version
```

---

## 2. FastAPI 0.168.0

**Kya hai:** Python se **web API** banane wala framework (browser/app ko data dena).
**Is project me:** `/api/invoices/upload`, `/confirm`, `/analytics/spend` endpoints yahin hain.
**Kahan use:** modern backend APIs, microservices, ML model serving.
**Install (CMD):**
```powershell
& "C:\Users\intel\anaconda3\python.exe" -m pip install fastapi
```
**Verify:**
```powershell
& "C:\Users\intel\anaconda3\python.exe" -c "import fastapi; print(fastapi.__version__)"
```

---

## 3. Uvicorn 0.40.0

**Kya hai:** FastAPI app ko **chalane wala server**.
**Is project me:** local pe `http://localhost:8000` par API chalata hai.
**Kahan use:** production me bhi ASGI server ke taur pe.
**Install:**
```powershell
& "C:\Users\intel\anaconda3\python.exe" -m pip install "uvicorn[standard]"
```
**Run + Verify:**
```powershell
cd D:\DataScience-Project\backend
& "C:\Users\intel\anaconda3\python.exe" -m uvicorn app.main:app --reload --port 8000
# browser me: http://localhost:8000/health  -> {"status":"ok"}
```

---

## 4. python-multipart 0.0.32

**Kya hai:** HTTP me **file upload** ka support.
**Is project me:** invoice image upload karne ke liye zaroori.
**Kahan use:** koi bhi form jahan file/image bheji jati hai.
**Install:** `pip install python-multipart` (requirements.txt me hai).
**Verify:** `python -c "import multipart; print('ok')"`

---

## 5. Pydantic 2.13.4

**Kya hai:** data ke **shape/type check** karne wali library (Word, FieldResult, InvoiceRecord models).
**Is project me:** OCR word, field result aur final record ka structure define karta hai.
**Kahan use:** API request/response validation, config management.
**Install:** requirements.txt ke saath.
**Verify:** `python -c "import pydantic; print(pydantic.__version__)"`

---

## 6. OpenCV (opencv-python-headless 5.1.0.95)

**Kya hai:** **image processing** ki library — photo seedhi karna, noise hatana, black-white karna.
**Is project me:** OCR se pehle invoice photo ko saaf karta hai (accuracy badhti hai).
**Kahan use:** computer vision, camera apps, industrial inspection, medical images.
**Install:**
```powershell
& "C:\Users\intel\anaconda3\python.exe" -m pip install opencv-python-headless
```
**Verify:** `python -c "import cv2; print(cv2.__version__)"`

---

## 7. Tesseract 5 + pytesseract 0.3.13 ⭐ (sabse important)

**Kya hai:**
- **Tesseract** = asli OCR **engine** (native binary, C++ me bana) — text ko image se padhta hai
- **pytesseract** = sirf ek **Python wrapper** — andar se `subprocess` se `tesseract` binary ko chalata hai (F38)

**Is project me:** invoice se words + unki jagah (x,y) nikalta hai. Bilingual: `eng+hin`.
**Kahan use:** invoice/document digitization, license plate reading, scanned books, form processing.

**Install A — CMD (jo main kar raha hoon):**
```powershell
conda install -c conda-forge tesseract=5.0.0
tesseract --version
tesseract --list-langs
```
> conda-forge official Tesseract nahi, package provider hai — par wahi Tesseract 5 engine.

**Install B — Manual GUI (official docs khud link karte hain):**
1. https://github.com/UB-Mannheim/tesseract/wiki → installer download (64-bit)
2. Install me **"Additional language data → Hindi"** select karein ✅
3. `C:\Program Files\Tesseract-OCR` ko **PATH** me add karein
4. Verify: `tesseract --version`

**Hindi language data (agar conda me na ho):**
```powershell
# official tessdata se hin.traineddata download karke is folder me rakhein:
C:\Users\intel\anaconda3\Library\share\tessdata\
```
Agar Python ko binary ka path batana ho — **code edit ki zarurat nahi**, bas env var set karein:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Ya `.env` me likhein: `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe`
(Code is path ko automatically `pytesseract` ko de deta hai.)

**Verify (final):**
```powershell
tesseract --version
tesseract --list-langs
& "C:\Users\intel\anaconda3\python.exe" -c "import pytesseract; print(pytesseract.get_tesseract_version())"
```

---

## 8. NumPy 2.4.6

**Kya hai:** numbers/arrays ka fast math.
**Is project me:** image arrays, ML scores, confidence calculations.
**Kahan use:** har jagah jahan matrix/array computations hote hain.
**Install:** requirements.txt ke saath. **Verify:** `python -c "import numpy; print(numpy.__version__)"`

---

## 9. pandas 3.0.3

**Kya hai:** **table/data** handle karne ki library (Excel/CSV jaisa).
**Is project me:** extracted fields ko DataFrame me dikhana, spend summary banana.
**Kahan use:** data analysis, reports, CSV/Excel processing.
**Verify:** `python -c "import pandas; print(pandas.__version__)"`

---

## 10. scikit-learn 1.9.0 + joblib 1.5.3 ⭐ (humara trained ML)

**Kya hai:** ML library. Humne isse **TF-IDF + Logistic Regression** classifier train kiya (1,955 samples, 94.9% accuracy — F32/F34).
**Is project me:** label text ("Bill No") ko 30 me se sahi column batata hai. `joblib` trained model ko file me save karta hai.
**Kahan use:** classification, regression, clustering, model persistence.
**Train + Verify:**
```powershell
cd D:\DataScience-Project\backend
& "C:\Users\intel\anaconda3\python.exe" -c "from app.field_classifier import train_and_save; print(train_and_save())"
```
Output: `(0.949, 1955)` aur `backend\app\data\field_classifier.joblib` ban jayega.

---

## 11. RapidFuzz 3.14.7

**Kya hai:** **do strings kitni similar hain** — ye batata hai (fuzzy matching).
**Is project me:** "Bill No" vs "Inv No" jaise aliases match karne me madad.
**Kahan use:** search, autocorrect, duplicate detection, entity matching.
**Verify:** `python -c "from rapidfuzz import fuzz; print(fuzz.ratio('bill no','bill no'))"`

---

## 12. requests 2.34.2

**Kya hai:** HTTP calls karne ki simple Python library.
**Is project me:** Supabase ke REST API se data save/fetch karna.
**Kahan use:** API integration, web scraping, microservices calls.
**Verify:** `python -c "import requests; print(requests.__version__)"`

---

## 13. Node.js 24.17.0 + npm 11.13.0

**Kya hai:** Node = JavaScript runtime; npm = package installer.
**Is project me:** React + Vite frontend build karna.
**Kahan use:** frontend tooling, JavaScript servers.
**Install (manual):** https://nodejs.org → LTS installer.
**⚠️ Is PC pe `npm` PowerShell policy se block hai — `npm.cmd` use karein:**
```powershell
& "C:\Program Files\nodejs\npm.cmd" --version
cd D:\DataScience-Project\frontend
& "C:\Program Files\nodejs\npm.cmd" install
& "C:\Program Files\nodejs\npm.cmd" run build
```

---

## 14. React 19 + Vite 7

**Kya hai:** React = UI banane ki library; Vite = fast dev server + build tool.
**Is project me:** upload card, review table, Confirm button, colors — sab yahin.
**Kahan use:** modern websites/dashboards (Swiggy, Netflix jaasi UIs).
**Install:** `npm install` (package.json se). **Verify:** `npm run build` → `dist\` folder bane.

---

## 15. Supabase (Postgres + Storage)

**Kya hai:** cloud me **database + files** — free tier available.
**Is project me:** invoices, fields, audit log, images persist karna (optional; local JSON fallback hai).
**Kahan use:** app backends, auth, realtime apps.
**Setup:**
1. https://supabase.com → free project banayein
2. SQL Editor me `D:\DataScience-Project\database\schema.sql` chalayein
3. `backend\.env.example` ko `.env` me copy karke URL + key daalein
**Verify:** Supabase dashboard me `invoices` table dikhna chahiye.

---

## 16. Docker

**Kya hai:** app ko **poora package** (code + runtime + system tools) me band kar deta hai — "delivery box".
**Is project me:** Render pe backend ke saath **Tesseract binary** bhi le jata hai (apt-get se).
**Kahan use:** deployment, microservices, reproducible environments.
**Install (manual):** https://www.docker.com/products/docker-desktop
**Build + Run (CMD):**
```powershell
cd D:\DataScience-Project\backend
docker build -t invoicelens-api .
docker run -p 8000:8000 invoicelens-api
```
**Verify:** `http://localhost:8000/health`

---

## 17. Render + Vercel

**Kya hai:** dono **free hosting** platforms.
- **Render** → backend (Docker)
- **Vercel** → frontend (Vite)
**Kahan use:** portfolio projects, MVP deployments, prototypes.
**Deploy:**
1. Render: `backend\render.yaml` se Docker web service; env vars set karein
2. Vercel: `frontend` folder import karein (Vite auto-detect)
3. Backend me `CORS_ORIGINS` = Vercel URL
**Verify:** dono URLs开放 → health check + UI load.

---

## 18. Poori local run (copy-paste)

```powershell
# 1. backend dependencies
cd D:\DataScience-Project\backend
& "C:\Users\intel\anaconda3\python.exe" -m pip install -r requirements.txt

# 2. backend start
& "C:\Users\intel\anaconda3\python.exe" -m uvicorn app.main:app --reload --port 8000

# 3. frontend ( nayi terminal )
cd D:\DataScience-Project\frontend
& "C:\Program Files\nodejs\npm.cmd" install
& "C:\Program Files\nodejs\npm.cmd" run dev
# browser: http://localhost:5173
```

---

## 19. Verify checklist (ek-ek karke)

| # | Check | Command / expectation |
|---|-------|----------------------|
| 1 | Python | `python --version` → 3.14.6 |
| 2 | Backend deps | `import fastapi, cv2, pytesseract, rapidfuzz, sklearn` → errors nahi |
| 3 | Tesseract | `tesseract --version` + `--list-langs` me `eng`, `hin` |
| 4 | Trained ML | `train_and_save()` → `(0.949, 1955)` |
| 5 | Matcher | smoke test → `Bill No → invoice_no` |
| 6 | Frontend | `npm.cmd run build` → `dist\` |
| 7 | API | `/health` → `{"status":"ok"}` |
| 8 | End-to-end OCR | `python -m app.smoke_test` (workdir backend) → 9 lines mapped from synthetic invoice |

---

## 20. Common problems + fixes

| Problem | Fix |
|---------|-----|
| `npm.ps1 cannot be loaded` | `npm.cmd` use karein |
| `tesseract is not installed or not in PATH` | conda install ya UB Mannheim + PATH |
| Hindi text nahi padha | `hin.traineddata` ko tessdata folder me rakhein |
| Render free service slow | 15 min idle → spin down; `/health` ping sistem karein |
| Supabase na ho | app local JSON me save karta hai — chal jayega |

---

## 21. Official sources (report me cite karein)

- Python/Anaconda: https://www.anaconda.com/download
- FastAPI: https://fastapi.tiangolo.com
- OpenCV: https://opencv.org
- Tesseract docs: https://tesseract-ocr.github.io/tessdoc/Installation.html
- Tesseract GitHub: https://github.com/tesseract-ocr/tesseract
- Tessdata (languages): https://github.com/tesseract-ocr/tessdata
- scikit-learn: https://scikit-learn.org
- React: https://react.dev · Vite: https://vite.dev
- Supabase: https://supabase.com/docs
- Docker: https://docs.docker.com
- Render: https://render.com/docs · Vercel: https://vercel.com/docs

---

## 22. Kya kahan hai? (project files vs tools) ⭐

| Cheez | Kahan rehti hai | Kya hai |
|-------|----------------|---------|
| **Saara project code** | `D:\DataScience-Project\...` | tumhari files — sab yahin (rule S4) |
| `smoke_test.py` | `D:\DataScience-Project\backend\app\smoke_test.py` | project ka test file ✅ |
| `synthetic_invoice.png` | `D:\DataScience-Project\samples\` | test invoice |
| **Python interpreter** | `C:\Users\intel\anaconda3\python.exe` | sirf **chalane wala engine** — yahan code nahi likha |
| pip se installed packages | `C:\Users\intel\anaconda3\Lib\site-packages\` | toolbox me ana normal hai |
| Tesseract binary (conda) | `C:\Users\intel\anaconda3\Library\bin\tesseract.exe` | tool — project file nahi |

**`python -m app.smoke_test` ka matlab:** "*jo folder abhi terminal me khula hai* (backend) uske andar `app\smoke_test.py` chalao." `-m` ka Anaconda se koi lena-dena nahi hai 😄

Matlab: **code D drive me, engine Anaconda me** — dono alag. Kabhi bhi koi nayi project file Anaconda me mat banana.

---

## 23. Actual local status (2026-12-13) ✅

| Cheez | Value |
|-------|-------|
| Tesseract binary | `C:\Program Files\Tesseract-OCR\tesseract.exe` (v5.4.0.20240606) |
| Languages | `eng`, `hin`, `osd` — Hindi `hin.traineddata` project ke `tools\tessdata` me hai |
| `TESSDATA_PREFIX` | `D:\DataScience-Project\tools\tessdata` (User env var — admin ki zarurat nahi) |
| `TESSERACT_CMD` | `C:\Program Files\Tesseract-OCR\tesseract.exe` (User env var) |
| Real OCR test | `python -m app.smoke_test` → 42 words, 11 pairs, 9/9 real fields correct |

Test chalane ke liye naye terminal me yahi env vars already available honge (User level set hain).
Agar kisi shell me na dikhein:
```powershell
$env:TESSDATA_PREFIX="D:\DataScience-Project\tools\tessdata"
$env:TESSERACT_CMD="C:\Program Files\Tesseract-OCR\tesseract.exe"
cd D:\DataScience-Project\backend
& "C:\Users\intel\anaconda3\python.exe" -m app.smoke_test
```
