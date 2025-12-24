# 🐳 GitHub Container Registry (GHCR) Deployment Guide

**Repository:** https://github.com/ganeshchavan786/Subscription-Managment-.git  
**Status:** Open Source (Free Plan)

---

## 📋 Overview

This project uses **GitHub Container Registry (GHCR)** for Docker image storage and deployment. GHCR provides:
- ✅ **Unlimited public images** (FREE)
- ✅ **No pull limits** for public images
- ✅ **Native GitHub integration**
- ✅ **Version management** with tags

---

## 🚀 Quick Start

### 1. **Automatic Build (GitHub Actions)**

When you push code to `main` branch, GitHub Actions automatically:
- Builds Docker image
- Pushes to GHCR
- Tags as `latest`

**No manual steps needed!**

### 2. **Manual Build & Push**

```bash
# Login to GHCR
docker login ghcr.io -u ganeshchavan786

# Build image
docker build -t ghcr.io/ganeshchavan786/subscription-managment:latest .

# Push image
docker push ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## 📦 Image Tags

### Available Tags:
- `latest` - Latest stable build (main branch)
- `main` - Main branch build
- `v1.0.0`, `v1.0`, `v1` - Version tags
- `main-<sha>` - Commit-based tags

### Pull Image:
```bash
docker pull ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## 🔄 CI/CD Workflow

### Automatic Triggers:
1. **Push to main** → Build & push `latest` tag
2. **Create tag (v*)** → Build & push version tag
3. **Pull Request** → Build only (no push)
4. **Manual trigger** → Build & push on demand

### Workflow File:
`.github/workflows/docker-ghcr.yml`

---

## 🏗️ Local Development

### Build Locally:
```bash
docker build -t subscription-saas:local .
docker run -p 8101:8101 subscription-saas:local
```

### Use GHCR Image:
```bash
docker pull ghcr.io/ganeshchavan786/subscription-managment:latest
docker run -p 8101:8101 ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## 🚢 Deployment

### Using Docker Compose:
```yaml
version: '3.8'
services:
  web:
    image: ghcr.io/ganeshchavan786/subscription-managment:latest
    ports:
      - "8101:8101"
    environment:
      - DATABASE_URL=...
```

### Using Docker Run:
```bash
docker run -d \
  --name subscription-saas \
  -p 8101:8101 \
  -e DATABASE_URL=... \
  ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## 🔐 Authentication

### For Public Images:
- **No authentication needed** for pull
- Anyone can pull: `docker pull ghcr.io/ganeshchavan786/subscription-managment:latest`

### For Push (GitHub Actions):
- Uses `GITHUB_TOKEN` automatically
- No manual setup needed

### For Manual Push:
1. Create GitHub Personal Access Token (PAT)
2. Permissions: `write:packages`
3. Login: `docker login ghcr.io -u ganeshchavan786`

---

## 📊 Image Management

### View Images:
- GitHub Repo → Packages → `subscription-managment`
- Or visit: `https://github.com/ganeshchavan786?tab=packages`

### Delete Old Images:
- GitHub Repo → Packages → Select image → Package settings → Delete

---

## 🏷️ Version Tagging

### Create Version Tag:
```bash
# Create git tag
git tag v1.0.0
git push origin v1.0.0

# GitHub Actions will automatically build and push
```

### Pull Specific Version:
```bash
docker pull ghcr.io/ganeshchavan786/subscription-managment:v1.0.0
```

---

## 📝 Best Practices

1. **Always tag versions** before major releases
2. **Use `latest`** for development
3. **Use version tags** (`v1.0.0`) for production
4. **Clean up old images** regularly
5. **Monitor GitHub Actions** for build status

---

## 🔍 Troubleshooting

### Build Fails:
- Check GitHub Actions logs
- Verify Dockerfile syntax
- Check repository permissions

### Push Fails:
- Verify `GITHUB_TOKEN` permissions
- Check if package exists
- Verify image name format

### Pull Fails:
- Check image name and tag
- Verify image is public
- Check network connectivity

---

## 📚 Related Documentation

- [Docker Quick Start](./DOCKER_QUICK_START.md)
- [Docker Compose Guide](./docker-compose.yml)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

---

## ✅ Status

- ✅ GitHub Actions workflow configured
- ✅ GHCR integration ready
- ✅ Automatic builds enabled
- ✅ Open source (free plan)

---

**Last Updated:** 2025-12-24  
**Repository:** https://github.com/ganeshchavan786/Subscription-Managment-.git

