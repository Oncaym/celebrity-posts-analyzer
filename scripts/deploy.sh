#!/bin/bash

# Celebrity Posts Analyzer - Deployment Script
# This script helps deploy the application to DigitalOcean

echo "🚀 Celebrity Posts Analyzer Deployment Script"
echo "=============================================="

# Check if doctl is installed
if ! command -v doctl &> /dev/null; then
    echo "❌ doctl CLI not found. Please install it first:"
    echo "   https://docs.digitalocean.com/reference/doctl/how-to/install/"
    exit 1
fi

# Check if user is authenticated
if ! doctl auth list &> /dev/null; then
    echo "❌ Not authenticated with DigitalOcean. Please run:"
    echo "   doctl auth init"
    exit 1
fi

echo ""
echo "📦 What would you like to deploy?"
echo "1) Full application (App Platform)"
echo "2) Create Spaces bucket"
echo "3) Create PostgreSQL database"
echo "4) Setup environment variables"
echo "5) Deploy everything"
read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        echo ""
        echo "🔧 Deploying to App Platform..."
        doctl apps create --spec config/digitalocean.yaml
        echo "✅ App deployment initiated!"
        ;;
    2)
        read -p "Enter Spaces bucket name (default: celebrity-posts): " bucket_name
        bucket_name=${bucket_name:-celebrity-posts}
        echo "🪣 Creating Spaces bucket: $bucket_name"
        # Note: Spaces must be created via web console or API
        echo "Please create the bucket manually at:"
        echo "https://cloud.digitalocean.com/spaces"
        ;;
    3)
        echo "🗄️ Creating PostgreSQL database..."
        doctl databases create celebrity-db --engine pg --region nyc3 --size db-s-1vcpu-1gb
        echo "✅ Database creation initiated!"
        ;;
    4)
        echo "⚙️ Environment variables setup"
        echo "Please set the following secrets in your App Platform settings:"
        echo "- REPLICATE_API_TOKEN"
        echo "- DO_SPACES_KEY"
        echo "- DO_SPACES_SECRET"
        echo "- TWITTER_API_KEY (optional)"
        echo "- TWITTER_API_SECRET (optional)"
        ;;
    5)
        echo "🚀 Full deployment starting..."
        echo "Step 1: Creating database..."
        doctl databases create celebrity-db --engine pg --region nyc3 --size db-s-1vcpu-1gb
        
        echo ""
        echo "Step 2: Deploying application..."
        doctl apps create --spec config/digitalocean.yaml
        
        echo ""
        echo "✅ Deployment complete!"
        echo ""
        echo "📝 Next steps:"
        echo "1. Set environment variables in App Platform settings"
        echo "2. Create Spaces bucket manually"
        echo "3. Wait for deployment to complete"
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "✨ Done! Check your DigitalOcean dashboard for status."
