# 🐳 Docker Image on GitHub Container Registry

**Image:** `ghcr.io/ganeshchavan786/subscription-managment:latest`  
**Repository:** https://github.com/ganeshchavan786/Subscription-Managment-.git

---

## 🚀 Quick Start

### Pull and Run:
```bash
docker pull ghcr.io/ganeshchavan786/subscription-managment:latest
docker run -p 8101:8008 ghcr.io/ganeshchavan786/subscription-managment:latest
```

### Using Docker Compose:
```yaml
services:
  web:
    image: ghcr.io/ganeshchavan786/subscription-managment:latest
    ports:
      - "8101:8008"
```

---

## 📦 Available Tags

- `latest` - Latest stable build
- `main` - Main branch build
- `v1.0.0`, `v1.0`, `v1` - Version tags

---

## 🔄 Automatic Builds

Every push to `main` branch automatically:
- Builds Docker image
- Pushes to GHCR
- Tags as `latest`

**No manual steps needed!**

---

## 📚 Documentation

- [GHCR Deployment Guide](./docs/GHCR_DEPLOYMENT_GUIDE.md)
- [GHCR Setup Complete](./docs/GHCR_SETUP_COMPLETE.md)
- [Docker Quick Start](./docs/DOCKER_QUICK_START.md)

---

## 🔗 Links

- **GitHub Repository:** https://github.com/ganeshchavan786/Subscription-Managment-.git
- **Package Registry:** https://github.com/ganeshchavan786?tab=packages
- **GitHub Actions:** https://github.com/ganeshchavan786/Subscription-Managment-/actions

---

**Status:** ✅ Open Source (Free Plan) | ✅ Automatic CI/CD | ✅ Unlimited Public Images

