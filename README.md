# 💊 DAWAR PHARMACY
### Pharmacy Management System

DAWAR PHARMACY is a Python-based Pharmacy Management System developed using Object-Oriented Programming (OOP), Streamlit, and SQLite.

The system helps automate basic pharmacy operations, including medicine inventory management, expiry monitoring, billing, and sales record management.

## 🚀 Features

- **Dashboard:** Overview of pharmacy activities.
- **Inventory Management:** Add, search, update, and delete medicines.
- **Stock Management:** Monitor available medicine quantities.
- **Expiry Management:** Identify expired medicines and medicines approaching expiry within 30 days.
- **Shopping Cart:** Add and manage selected medicines.
- **Billing System:** Calculate purchase totals and process sales.
- **PDF Receipts:** Generate downloadable PDF receipts.
- **Sales History:** View previous transactions.
- **CSV Export:** Export sales records.
- **Admin Login:** Restrict inventory management to the administrator.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OOP | Code organization |
| Streamlit | Web application interface |
| SQLite | Database management |
| ReportLab | PDF receipt generation |
| Pandas | Data handling dependency |
| GitHub | Version control and source code hosting |
| Streamlit Community Cloud | Application deployment |

## 📁 Project Structure

```text
DAWAR_PHARMACY/
│
├── app.py
├── main.py
├── database.py
├── requirements.txt
├── .gitignore
│
└── .streamlit/
    └── secrets.toml
```

**Note:** The database file and `secrets.toml` are excluded from GitHub for security.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/m-dawar-ai/DAWAR_PHARMACY.git
```

### 2. Open the project directory

```bash
cd DAWAR_PHARMACY
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure administrator credentials

Create a file named `.streamlit/secrets.toml`:

```toml
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "YOUR_PASSWORD"
```

Replace the placeholder with your own password.

### 5. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your web browser.

## 🌐 Deployment

The application is deployed using **Streamlit Community Cloud**.

GitHub Repository:

https://github.com/m-dawar-ai/DAWAR_PHARMACY

## 🔐 Security Notes

- Administrator credentials are stored separately using Streamlit Secrets.
- Database and secret configuration files are excluded from GitHub.
- Inventory management requires administrator authentication.

**Deployment note:** The current SQLite setup is suitable for demonstration, but persistent database hosting is recommended for reliable long-term storage.

## 🎓 Project Purpose

This project demonstrates practical implementation of Python Object-Oriented Programming, database integration, web application development, and basic pharmacy management automation.

---

**Developed by:** Muneeb Khan

**Project Name:** DAWAR PHARMACY

**Field:** Electrical Engineering (AI & Computing)
