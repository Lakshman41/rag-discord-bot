#!/bin/bash

# Web3 RAG Discord Bot Startup Script
# This script ensures only one instance of the bot runs at a time

echo "🚀 Starting Web3 RAG Discord Bot..."

# Kill any existing bot processes
echo "🧹 Cleaning up existing bot processes..."
pkill -f "python main.py" 2>/dev/null || true
pkill -f "discord_bot.py" 2>/dev/null || true

# Wait a moment for processes to terminate
sleep 2

# Check if any bot processes are still running
if pgrep -f "python main.py" > /dev/null; then
    echo "⚠️  Warning: Some bot processes may still be running"
    echo "   Please manually kill them with: pkill -f 'python main.py'"
    exit 1
fi

# Activate virtual environment
echo "🐍 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "   Please copy env.example to .env and configure it"
    exit 1
fi

# Start the bot
echo "🤖 Starting bot..."
python main.py
