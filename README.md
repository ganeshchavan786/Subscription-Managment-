# Subscription SaaS - FastAPI Application

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

A comprehensive Subscription Management System built with FastAPI, featuring role-based access control, audit trails, email notifications, and advanced reporting capabilities.

## 🚀 Quick Start

### Option 1: Docker/Podman (Recommended)

```bash
# Using Docker
docker-compose up -d

# Using Podman
podman compose up -d

# Access application
# http://localhost:8008
```

See [Docker Setup Guide](docs/DOCKER_SETUP.md) for details.

### Option 2: Local Development (Hot Reload)

```bash
# Install dependencies
pip install -r requirements.txt

# Run with hot-reload (automatic Python file reload)
uvicorn app.main:app --reload --port 8008

# Or use the provided script
.\tools\start_local_dev.bat
```

**Hot Reload Features:**
- ✅ Python files (`.py`) - Automatic reload on save
- ⚠️ JavaScript/CSS files - Manual browser refresh needed
- See [Hot Reload Guide](docs/HOT_RELOAD_EXPLANATION.md) for details

### Option 3: Dual Environment (Local Dev + Containers)

Run both Podman containers (port 8008) and local dev server (port 8009) simultaneously:

```bash
# Start Podman containers
podman compose up -d  # Runs on port 8008

# Start local dev server
.\tools\start_local_dev_port_8009.bat  # Runs on port 8009
```

See [Dual Environment Guide](docs/RUNNING_BOTH_ENVIRONMENTS.md) for details.

## 📋 Features

### Core Features
- **Customer Management** - Create, update, and manage customers
- **Product Management** - Manage subscription products with pricing
- **Subscription Management** - Track and manage customer subscriptions
- **Advanced Reporting** - Financial, retention, billing, growth, and usage reports
- **Expiry Reports** - Month-wise subscription expiry tracking with financial year filters

### Security & Access Control
- **User Authentication** - JWT-based authentication with secure password hashing
- **Dual Authentication** - Supports both cookie-based (server-side) and token-based (API) authentication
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
- **Background Jobs** - Queue-based job processing for emails, reports, and imports

### Additional Features
- **Mobile Responsive** - Professional UI that works on all devices
- **Email Notifications** - Automated subscription reminders
- **Export Functionality** - Export reports and audit trails to CSV
- **Search & Filtering** - Advanced filtering across all modules
- **Background Processing** - Redis-based job queue for heavy tasks

## 🛠️ Technology Stack

- **Backend:** FastAPI, Python 3.8+
- **Database:** SQLite (default) or PostgreSQL/MySQL
- **Job Queue:** Redis + RQ
- **Authentication:** JWT (Cookie-based + Token-based)
- **Frontend:** Jinja2 Templates, Vanilla JavaScript
- **Containerization:** Docker, Docker Compose, Podman
- **Development:** Hot Reload with Uvicorn WatchFiles

## 📁 Project Structure

```
SubscriptionSaas/
├── app/
│   ├── controllers/      # API endpoints
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── workers/          # Background job workers
│   ├── utils/           # Utility functions
│   └── main.py          # FastAPI application
├── templates/            # HTML templates
├── static/
│   ├── css/             # Stylesheets
│   └── js/              # JavaScript files
├── docs/                # Documentation
├── scripts/             # Utility scripts
├── tools/               # Utility scripts (.bat, .ps1, .sh)
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker/Podman image definition
├── docker-compose.yml   # Docker Compose configuration
└── README.md           # This file
```

## 🔐 Default Credentials

After first run, create an admin user via the registration page or directly in the database.

**Note:** Make sure to change default credentials in production!

## 📖 Usage

### Getting Started

1. Start the application (Docker or local)
2. Register a new user (first user will be admin)
3. Login and configure email settings (Admin → Email Settings)
4. Start adding customers, products, and subscriptions

### Admin Features

- **Email Settings**: Configure SMTP for email notifications
- **User Management**: Create and manage users
- **Role & Permissions**: Configure role-based permissions
- **Audit Trail**: View complete system activity history
- **Activity Logs**: Monitor system logs
- **Background Jobs**: Monitor and manage background job queue

### Reports

- **Reports**: Basic subscription reports
- **Advanced Reports**: Financial, retention, billing, growth, and usage reports
- **Expiry Report**: Month-wise subscription expiry tracking

## 🐳 Docker/Podman Deployment

### Quick Start

**Docker:**
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**Podman:**
```bash
# Build and start
podman compose up -d

# View logs
podman compose logs -f

# Stop
podman compose down
```

### Services

- **Web:** FastAPI application (port 8008)
- **Redis:** Job queue (port 6379)
- **Worker:** Background job processor

### Updating Containers

**After code changes:**
- **JavaScript/CSS:** `podman compose restart web` (5 seconds)
- **Python code:** `podman compose down && podman compose build && podman compose up -d` (2-5 minutes)

See [Podman Update Guide](docs/PODMAN_UPDATE_GUIDE.md) for complete workflow.

See [Docker Setup Guide](docs/DOCKER_SETUP.md) for complete documentation.

## 🧪 Testing

Run tests with pytest:

```bash
pytest
```

## 📝 API Documentation

Once the application is running, API documentation is available at:

- Swagger UI: `http://localhost:8008/docs`
- ReDoc: `http://localhost:8008/redoc`

## 📚 Documentation

### Getting Started
- [Quick Start Guide](docs/QUICK_START.md)
- [Local Development Guide](docs/LOCAL_DEVELOPMENT_WINDOWS.md)
- [Hot Reload Explanation](docs/HOT_RELOAD_EXPLANATION.md)

### Deployment
- [Docker Setup](docs/DOCKER_SETUP.md)
- [Podman Update Guide](docs/PODMAN_UPDATE_GUIDE.md)
- [Docker Update Workflow](docs/DOCKER_UPDATE_WORKFLOW.md)

### Network & Access
- [Network Access Guide](docs/NETWORK_ACCESS_GUIDE.md)
- [ZeroTier VPN Access](docs/ZEROTIER_ACCESS_GUIDE.md)
- [Team Access Guide](docs/TEAM_ACCESS_GUIDE.md)

### Automation
- [Auto-Start Guide](docs/AUTO_START_GUIDE.md)
- [WSL Setup](docs/WSL_RESTART_GUIDE.md)

### Development
- [Running Both Environments](docs/RUNNING_BOTH_ENVIRONMENTS.md)
- [Dual Environment Quick Start](docs/DUAL_ENVIRONMENT_QUICK_START.md)

### Integration
- [Integration Guide](docs/integration/INTEGRATION_SUMMARY.md)

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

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
- Redis for job queue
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
- ✅ Background Jobs: Complete
- ✅ Docker Support: Complete
- 🔄 Continuous Improvement: In Progress

---

**Made with ❤️ for the open source community**

## 🎯 Quick Links

- [Documentation](docs/)
- [Contributing Guidelines](CONTRIBUTING.md)
- [License](LICENSE)
- [Docker Quick Start](docs/DOCKER_QUICK_START.md)
- [Podman Update Quick Reference](docs/PODMAN_UPDATE_QUICK_REFERENCE.md)
- [Local Dev Quick Start](docs/LOCAL_DEV_QUICK_START.md)

## 🔄 Recent Updates

### Authentication Improvements
- ✅ Dual authentication support (Cookies + JWT tokens)
- ✅ Fixed 401 Unauthorized errors across all pages
- ✅ Improved API call handling with `credentials: 'include'`

### Development Experience
- ✅ Hot reload for Python files (automatic)
- ✅ Static files volume mount for instant JS/CSS updates
- ✅ Dual environment support (containers + local dev)

### Documentation
- ✅ Comprehensive Podman update workflow
- ✅ Hot reload explanation guide
- ✅ Local development setup guide
