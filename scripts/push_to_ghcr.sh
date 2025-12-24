#!/bin/bash
# Push Docker image to GitHub Container Registry (GHCR)
# Usage: ./scripts/push_to_ghcr.sh [tag]

set -e

# Configuration
GITHUB_USERNAME="ganeshchavan786"
IMAGE_NAME="subscription-managment"
REGISTRY="ghcr.io"
TAG="${1:-latest}"

# Full image name
FULL_IMAGE_NAME="${REGISTRY}/${GITHUB_USERNAME}/${IMAGE_NAME}:${TAG}"

echo "=========================================="
echo "Pushing Docker Image to GHCR"
echo "=========================================="
echo "Image: ${FULL_IMAGE_NAME}"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running"
    exit 1
fi

# Login to GHCR (if not already logged in)
echo "📝 Checking GHCR authentication..."
if ! docker info | grep -q "ghcr.io"; then
    echo "Please login to GHCR:"
    echo "  docker login ${REGISTRY} -u ${GITHUB_USERNAME}"
    echo ""
    echo "You'll need a GitHub Personal Access Token (PAT) with 'write:packages' permission"
    read -p "Press Enter after logging in..."
fi

# Build image
echo "🔨 Building Docker image..."
docker build -t "${FULL_IMAGE_NAME}" .

# Push image
echo "📤 Pushing image to GHCR..."
docker push "${FULL_IMAGE_NAME}"

echo ""
echo "✅ Successfully pushed: ${FULL_IMAGE_NAME}"
echo ""
echo "To pull this image:"
echo "  docker pull ${FULL_IMAGE_NAME}"
echo ""
echo "View on GitHub:"
echo "  https://github.com/${GITHUB_USERNAME}?tab=packages"

