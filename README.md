<p align="center">
  <img src="https://img.icons8.com/fluency/96/certificate.png" alt="CertifyMe Logo" width="80"/>
</p>

<h1 align="center">CertifyMe — Admin Portal</h1>



<p align="center">
  <b>A modern, full-stack certification opportunity management platform for administrators.</b>
</p>

<p align="center">
  <!-- <a href="https://certifyme-task.onrender.com" target="_blank"> -->
    <!-- <img src="https://img.shields.io/badge/🚀_Live_Demo-Click_Here-667eea?style=for-the-badge&logoColor=white" alt="Live Demo"/> -->
  <!-- </a> -->
  &nbsp;
  <a href="https://github.com/MahadevJagtap/CertifyMe-Task">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github" alt="GitHub"/>
  </a>
</p>

---
### 🌐 Open in Browser
```
http://127.0.0.1:5000
```

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square"/>
  <img src="https://img.shields.io/badge/Status-Active-4ade80?style=flat-square"/>
</p>

---

## 📸 Interface Preview

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/login.png" alt="Login Page"/>
      <p align="center"><b>🔐 Login Page</b></p>
    </td>
    <td width="50%">
      <img src="screenshots/signup.png" alt="Sign Up Page"/>
      <p align="center"><b>📝 Sign Up Page</b></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/dashboard.png" alt="Admin Dashboard"/>
      <p align="center"><b>📊 Admin Dashboard</b></p>
    </td>
    <td width="50%">
      <img src="screenshots/add_opportunity.png" alt="Add Opportunity Modal"/>
      <p align="center"><b>➕ Add Opportunity Modal</b></p>
    </td>
  </tr>
</table>

---

## ✨ Features

### 🔐 Authentication System
| Feature | Description |
|---|---|
| **Sign Up** | Full registration with name, email, password validation (≥8 chars, match confirmation) |
| **Login** | Email + password authentication with "Remember Me" for extended sessions |
| **Forgot Password** | Secure token-based reset links (1-hour expiry) with privacy-safe responses |
| **Password Reset** | Token-validated password change with full validation |

### 📋 Opportunity Management (Full CRUD)
| Feature | Description |
|---|---|
| **Create** | Add opportunities via a sleek modal form with real-time validation |
| **Read** | Dashboard cards with search/filter, detailed view modal with skill badges |
| **Update** | Edit with pre-filled forms, async updates without page refresh |
| **Delete** | Confirmation modal → animated removal from DOM |
| **Data Isolation** | Strict ownership — admins can only access their own data |

### 🎨 UI/UX
- 🌙 Premium dark theme with glassmorphism effects
- ✨ Smooth micro-animations and hover interactions
- 📱 Fully responsive design (mobile, tablet, desktop)
- 🔔 Toast notifications for real-time feedback
- 🔍 Client-side search filtering

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.10+, Flask 3.1 |
| **Database** | SQLite with Flask-SQLAlchemy |
| **Auth** | Flask-Login + Werkzeug (PBKDF2-SHA256 hashing) |
| **Token Security** | itsdangerous (URLSafeTimedSerializer) |
| **Frontend** | HTML5, Vanilla CSS, Vanilla JavaScript |
| **Typography** | Google Fonts (Inter) |
| **Icons** | Font Awesome 6.5 |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/MahadevJagtap/CertifyMe-Task.git
cd CertifyMe-Task

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

### 🌐 Open in Browser
```
http://127.0.0.1:5000
```

> The SQLite database is auto-created on first run. No manual setup needed.

---

## 📁 Project Structure

```
CertifyMe-Task/
│
├── app.py                      # Flask app — routes, auth, API endpoints
├── models.py                   # SQLAlchemy models (Admin, Opportunity)
├── requirements.txt            # Python dependencies
│
├── templates/                  # Jinja2 HTML templates
│   ├── base.html               #   └── Base layout with flash messages
│   ├── login.html              #   └── Login page
│   ├── signup.html             #   └── Registration page
│   ├── forgot_password.html    #   └── Forgot password page
│   ├── reset_password.html     #   └── Token-based password reset
│   ├── dashboard.html          #   └── Main dashboard with modals
│   ├── 404.html                #   └── Not found error page
│   └── 500.html                #   └── Server error page
│
├── static/
│   ├── css/style.css           # Complete dark-theme stylesheet
│   └── js/dashboard.js         # Async CRUD, modals, search, toasts
│
├── screenshots/                # UI screenshots for documentation
│   ├── login.png
│   ├── signup.png
│   ├── dashboard.png
│   └── add_opportunity.png
│
├── instance/
│   └── certifyme.db            # SQLite database (auto-generated)
│
└── README.md                   # You are here
```

---

## 🔌 API Reference

All opportunity endpoints require authentication and enforce strict ownership.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Redirect to dashboard or login |
| `GET/POST` | `/signup` | User registration |
| `GET/POST` | `/login` | User authentication |
| `GET` | `/logout` | End session |
| `GET/POST` | `/forgot-password` | Request password reset |
| `GET/POST` | `/reset-password/<token>` | Reset password with token |
| `GET` | `/dashboard` | Admin dashboard (HTML) |
| `GET` | `/api/opportunities` | List all opportunities (JSON) |
| `POST` | `/api/opportunities` | Create opportunity (JSON) |
| `GET` | `/api/opportunities/<id>` | Get opportunity details (JSON) |
| `PUT` | `/api/opportunities/<id>` | Update opportunity (JSON) |
| `DELETE` | `/api/opportunities/<id>` | Delete opportunity (JSON) |

### Example API Response
```json
{
  "success": true,
  "opportunity": {
    "id": 1,
    "name": "Summer Internship 2026",
    "category": "Internship",
    "duration": "3 Months",
    "start_date": "2026-06-01",
    "description": "A comprehensive internship program...",
    "skills": "Python, Flask, JavaScript",
    "future_opportunities": "Full-time position upon completion",
    "max_applicants": 25
  }
}
```

---

## 🔒 Security

| Measure | Implementation |
|---|---|
| **Password Hashing** | PBKDF2-SHA256 via Werkzeug |
| **Session Management** | Flask-Login with configurable session lifetime |
| **Reset Tokens** | Cryptographically signed, 1-hour expiry |
| **Data Isolation** | All queries scoped to authenticated admin's ID |
| **Error Privacy** | Generic login errors prevent email enumeration |
| **Forgot Password** | Same response regardless of email existence |

---

## 📊 Database Schema

```mermaid
erDiagram
    ADMIN ||--o{ OPPORTUNITY : creates
    ADMIN {
        int id PK
        string full_name
        string email UK
        string password_hash
        datetime created_at
    }
    OPPORTUNITY {
        int id PK
        int admin_id FK
        string name
        string category
        string duration
        string start_date
        text description
        text skills
        text future_opportunities
        int max_applicants
        datetime created_at
        datetime updated_at
    }
```

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/MahadevJagtap">Mahadev Jagtap</a>
</p>
