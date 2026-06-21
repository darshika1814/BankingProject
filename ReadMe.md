# Banking Management System

## 📌 Project Overview

The **Banking Management System** is a full-stack web application designed to simulate basic banking operations such as account management, transactions, and user interactions. This project demonstrates integration between frontend, backend, and database services deployed across different platforms.

---

## 🚀 Tech Stack

### Frontend

* HTML
* CSS
* JavaScript

### Backend

* FastAPI (Python)

### Database

* MySQL

---

## 🌐 Deployment Details

* **Frontend:** Deployed on Netlify
* **Backend:** Deployed on Render
* **Database:** Hosted on Railway

---

## 🔗 Live Application

👉 Frontend URL:
`https://banking-transactions-ui.netlify.app/`


---

## ⚙️ Features

* User account creation
* Deposit and withdrawal operations
* Balance inquiry
* Transfer fund to another account
* Delete account
* Backend API integration with FastAPI
* Persistent data storage using MySQL

---

## 🔌 Architecture Overview

1. The **frontend** (HTML/CSS/JS) interacts with backend APIs.
2. The **FastAPI backend** processes requests and handles business logic.
3. The backend connects to a **MySQL database** hosted on Railway.
4. Data flows securely between all services over HTTP.

---

## 🛠️ Setup Instructions (For Local Development)

### 1. Clone the Repository

```bash
git clone https://github.com/darshika1814/BankingProject
cd BankingProject
```

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. Database Configuration

* Update your MySQL connection string in the backend config file.
* Ensure Railway DB credentials are correctly set.

### 4. Frontend Setup

* Open `index.html` in your browser
  OR
* Use a live server extension in VS Code


### 5. Frontend Configuration

* Change the `API` variable in each HTML file to match your backend server URL  
  (e.g., Render URL or localhost during development)

---

## 🔐 Environment Variables

Make sure to configure the following in your backend:

* `DATABASE_URL`
* `CORS_ORIGIN` (Netlify frontend URL)

---

## 📄 Notes

* CORS is enabled in FastAPI to allow requests from the Netlify frontend.
* Backend APIs are hosted on Render and accessible publicly.
* Railway provides managed MySQL database services.

---