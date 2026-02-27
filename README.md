# Smart Task Manager (Super Simple Student Version)

This is a student-friendly full-stack productivity app:
- Auth (signup/login/logout)
- Projects CRUD
- Tasks CRUD + priority score
- Pagination on tasks

## Run locally

### Backend (Terminal 1)
```bash
cd server
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # Windows: copy .env.example .env

python seed.py
python app.py
```

### Frontend (Terminal 2)
```bash
cd client
npm install
npm run dev
```

Open: http://localhost:5173

Demo login: demo@example.com / password123
