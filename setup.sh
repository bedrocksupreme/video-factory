#!/bin/bash

# 1. Create folders if they don't exist (Safety check)
mkdir -p core
mkdir -p stages
mkdir -p output
mkdir -p logs

echo "=================================================="
echo "      VIDEO FACTORY - SETUP ROUTINE"
echo "=================================================="

# 2. Update Linux Package List
echo "[1/4] Refreshing package lists..."
sudo apt-get update -qq

# 3. Install Node.js (Required for yt-dlp)
echo "[2/4] Checking Node.js..."
if ! command -v node &> /dev/null; then
    sudo apt-get install -y nodejs npm > /dev/null 2>&1
else
    echo "✓ Node.js already installed"
fi

# 4. Install/Update yt-dlp (Video Downloader)
echo "[3/4] Updating Video Downloader (yt-dlp)..."
pip3 install --user --upgrade yt-dlp --break-system-packages --quiet

# 5. Install Python AI Library
echo "[4/4] Installing Google AI Library..."
pip3 install --user google-generativeai --break-system-packages --quiet

echo ""
echo "✅ Environment Ready!"
echo "👉 1. Edit 'config.json' to add your keys."
echo "👉 2. Create 'links.txt' with your YouTube URLs."
echo "👉 3. Run: python3 main.py --links links.txt --topic 'Your_Topic'"


