# Subscription SaaS - FastAPI Application

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)

A comprehensive Subscription Management System built with FastAPI, featuring role-based access control, audit trails, email notifications, and advanced reporting capabilities.

## 🚀 Features

### Core Features
- **Customer Management** - Create, update, and manage customers
- **Product Management** - Manage subscription products with pricing
- **Subscription Management** - Track and manage customer subscriptions
- **Advanced Reporting** - Financial, retention, billing, growth, and usage reports
- **Expiry Reports** - Month-wise subscription expiry tracking with financial year filters

### Security & Access Control
- **User Authentication** - JWT-based authentication with secure password hashing
- **Role-Based Access Control (RBAC)** - Admin, Staff, and Customer roles
- **Dynamic Permissions** - Configurable permissions per role via admin UI
- **Audit Trail** - Complete history of all system changes and activities
- **Activity Logs** - Comprehensive logging system for monitoring

### Admin Features
- **Email Configuration** - Support for Gmail, Yahoo, Outlook, and custom SMTP
- **User Management** - Create and manage users with role assignment
- **Permission Management** - Configure role permissions dynamically
- **Data Import** - CSV/Excel import for Customers, Products, and Subscriptions
- **System Settings** - View system statistics and configuration

### Additional Features
- **Mobile Responsive** - Professional UI that works on all devices
- **Email Notifications** - Automated subscription reminders
- **Export Functionality** - Export reports and audit trails to CSV
- **Search & Filtering** - Advanced filtering across all modules

## 📋 Requirements

- Python 3.8+
- SQLite (default) or PostgreSQL/MySQL
- Modern web browser

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/subscription-saas.git
cd subscription-saas
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment (Optional)

Create a `.env` file in the root directory:

```env
DATABASE_URL=sqlite:///./subscription_saas.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload --port 8008
```

The application will be available at `http://127.0.0.1:8008`

## 📁 Project Structure

```
SubscriptionSaas/
├── app/
│   ├── controllers/      # API endpoints
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── utils/           # Utility functions
│   └── main.py          # FastAPI application
├── templates/            # HTML templates
├── static/
│   ├── css/             # Stylesheets
│   └── js/              # JavaScript files
├── docs/                # Documentation
├── scripts/             # Utility scripts
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🔐 Default Credentials

After first run, create an admin user via the registration page or directly in the database.

**Note:** Make sure to change default credentials in production!

## 📖 Usage

### Getting Started

1. Start the application
2. Register a new user (first user will be admin)
3. Login and configure email settings (Admin → Email Settings)
4. Start adding customers, products, and subscriptions

### Admin Features

- **Email Settings**: Configure SMTP for email notifications
- **User Management**: Create and manage users
- **Role & Permissions**: Configure role-based permissions
- **Audit Trail**: View complete system activity history
- **Activity Logs**: Monitor system logs

### Reports

- **Reports**: Basic subscription reports
- **Advanced Reports**: Financial, retention, billing, growth, and usage reports
- **Expiry Report**: Month-wise subscription expiry tracking

## 🧪 Testing

Run tests with pytest:

```bash
pytest
```

## 📝 API Documentation

Once the application is running, API documentation is available at:

- Swagger UI: `http://127.0.0.1:8008/docs`
- ReDoc: `http://127.0.0.1:8008/redoc`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the amazing web framework
- SQLAlchemy for ORM
- All contributors and users of this project

## 📧 Support

For issues, questions, or contributions, please open an issue on GitHub.

## ⭐ Star History

If you find this project useful, please consider giving it a star ⭐ on GitHub!

## 📊 Project Status

- ✅ Core Features: Complete
- ✅ Authentication & Authorization: Complete
- ✅ Audit Trail: Complete
- ✅ Advanced Reporting: Complete
- ✅ Email Notifications: Complete
- ✅ Role & Permissions: Complete
- 🔄 Continuous Improvement: In Progress

---

**Made with ❤️ for the open source community**

## 🎯 Quick Links

- [Documentation](docs/)
- [Contributing Guidelines](CONTRIBUTING.md)
- [License](LICENSE)
- [GitHub Setup Guide](GITHUB_SETUP.md)

