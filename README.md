# 🍽️ Restaurant Billing System

> A full-featured, role-based Restaurant Billing & Management System built with Python and MySQL. Supports multi-level access control for Managers, Admins, Waiters, and Cashiers with complete audit trail logging.

---

## 📌 Overview

This CLI-based application manages end-to-end restaurant operations — from order taking to billing, staff management, menu control, discount handling, and revenue reporting. Designed with role-based access control (RBAC) to ensure each user only accesses relevant features.

---

## 🛠️ Tech Stack

| Tool | Usage |
|------|-------|
| Python | Core application logic |
| MySQL | Database (orders, staff, menu, billing) |
| mysql-connector-python | Database connectivity |
| python-dotenv | Secure credential management |
| CSV (built-in) | Bill export functionality |
| datetime (built-in) | Timestamp & audit logging |

---

## 👥 Role-Based Access Control

| Role | Permissions |
|------|------------|
| **Manager** | Full access — staff management, revenue reports, audit trails, discount control |
| **Admin** | Staff & menu management, revenue reports, bill export |
| **Waiter** | Take/modify/close orders, view menu |
| **Cashier** | Close orders, export bills |

---

## ✨ Key Features

- 🔐 **Secure Login System** — Role-based authentication for Manager, Admin, Staff
- 👨‍💼 **Staff Management** — Add, deactivate, reactivate staff with ID auto-generation
- 🍕 **Menu Management** — Add, update, deactivate/reactivate menu items
- 🧾 **Order Management** — Take orders, modify items, close & bill orders
- 💰 **Discount & Coupon System** — Create and manage discount codes
- 📊 **Revenue Reports** — Daily/monthly sales, peak hours, staff performance, GST collection
- 📁 **CSV Bill Export** — Export billing data filtered by role
- 🔍 **Audit Trail** — Complete change log with date filtering by Manager/Admin/Staff actions

---

## 📁 Project Structure

```
restaurant-billing-system/
│
├── py_code.py          # Main application logic
├── db_details.py       # Database connection (uses .env)
├── .env.example        # Environment variable template
├── .gitignore          # Excludes .env and cache files
├── requirements.txt    # Dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/srinagadivyac-gmailcom/restaurant-billing-system
cd restaurant-billing-system
```

### 2. Install Dependencies
```bash
pip install mysql-connector-python python-dotenv
```

### 3. Configure Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your MySQL credentials
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=RestaurantBillingSystem
```

### 4. Set Up MySQL Database
```sql
CREATE DATABASE RestaurantBillingSystem;
-- Then import your schema/tables
```

### 5. Run the Application
```bash
python py_code.py
```

---

## 🖥️ Application Flow

```
Login
├── Manager Dashboard
│   ├── Add Admin / Staff
│   ├── Revenue Reports (Sales, Peak Hours, GST, Discount Impact)
│   ├── Export Bills (CSV)
│   ├── Audit Trail (with date & role filters)
│   └── Discount Management
│
├── Admin Dashboard
│   ├── Staff Management
│   ├── Menu Management
│   └── Revenue Reports
│
├── Waiter Dashboard
│   ├── Take / Modify Orders
│   └── Close Orders
│
└── Cashier Dashboard
    ├── Close Orders
    └── Export Bills
```

---

## 📊 Revenue Reports Available

- Top-selling menu items
- Category-wise sales
- Daily & monthly revenue trends
- Average bill value per customer/table
- Peak hour sales analysis
- Staff-wise sales performance
- GST collection (daily/monthly)
- Coupon/discount impact on revenue

---

## 🔒 Security Notes

- Database credentials are stored in `.env` file (never committed to GitHub)
- `.gitignore` excludes `.env` and sensitive files
- Use `.env.example` as a template for setup

---

## 👩‍💻 Author

**Srinaga Divya Chunchula**  
Data Analyst | Python | SQL | MySQL  
📧 srinagadivyac@gmail.com  
🔗 [LinkedIn](https://www.linkedin.com/in/sri-naga-divya-chunchula-955b56288)  
🐙 [GitHub](https://github.com/srinagadivyac-gmailcom)
