# Team Task Manager

A full-stack collaborative task management web application built with React, Node.js, Express, and MongoDB.

## Features

- **User Authentication** — Signup, Login with JWT
- **Project Management** — Create projects, add/remove members by email
- **Role-Based Access** — Admin manages everything; Members view & update their tasks
- **Task Management** — Create, assign, edit, delete tasks with priority & due dates
- **Dashboard** — Live stats: total tasks, tasks by status, tasks per user, overdue tasks

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, React Router v6, TailwindCSS |
| Backend | Node.js, Express.js |
| Database | MongoDB Atlas |
| Auth | JWT (JSON Web Tokens) |
| HTTP Client | Axios |

## Local Setup

### Prerequisites
- Node.js >= 16
- A MongoDB Atlas account (free tier works)

### 1. Clone the repository
```bash
git clone <your-github-repo-url>
cd TeamTaskManager
```

### 2. Backend Setup
```bash
cd backend
npm install
```

Create a `.env` file in the `backend/` directory:
```
PORT=5000
MONGODB_URI=your_mongodb_atlas_connection_string
JWT_SECRET=your_strong_random_secret
NODE_ENV=development
FRONTEND_URL=http://localhost:3000
```

Start the backend:
```bash
npm run dev
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

Create a `.env` file in the `frontend/` directory:
```
REACT_APP_API_URL=http://localhost:5000/api
```

Start the frontend:
```bash
npm start
```

The app will open at `http://localhost:3000`.

## Deployment (Railway)

See the full deployment guide below or refer to [railway.app](https://railway.app).

**Environment variables needed on Railway:**

Backend:
```
MONGODB_URI=your_mongodb_atlas_uri
JWT_SECRET=your_strong_secret
NODE_ENV=production
FRONTEND_URL=https://your-frontend.up.railway.app
```

Frontend:
```
REACT_APP_API_URL=https://your-backend.up.railway.app/api
```

## Project Structure

```
TeamTaskManager/
├── backend/
│   ├── middleware/auth.js
│   ├── models/          # User, Project, Task
│   ├── routes/          # auth, projects, tasks, users, dashboard
│   └── server.js
└── frontend/
    └── src/
        ├── components/  # Navbar, ProtectedRoute
        ├── context/     # AuthContext
        └── pages/       # Login, Signup, Dashboard, Projects, ProjectDetail, Tasks
```

## Live Demo

🔗 **Live URL:** `<add after deployment>`  
📁 **GitHub:** `<your repo url>`
