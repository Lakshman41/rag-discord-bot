#!/bin/bash

# Web3 RAG Discord Bot Stop Script

echo "🛑 Stopping Web3 RAG Discord Bot..."

# Kill all bot processes
echo "🧹 Killing bot processes..."
pkill -f "python main.py" 2>/dev/null || true
pkill -f "discord_bot.py" 2>/dev/null || true

# Wait for processes to terminate
sleep 2

# Check if any processes are still running
if pgrep -f "python main.py" > /dev/null; then
    echo "⚠️  Some processes still running, force killing..."
    pkill -9 -f "python main.py" 2>/dev/null || true
fi

# Clean up lock file
echo "🧹 Cleaning up lock file..."
rm -f /tmp/web3_rag_bot.lock 2>/dev/null || true

# Final check
if pgrep -f "python main.py" > /dev/null; then
    echo "❌ Error: Could not stop all bot processes"
    echo "   Please manually kill them with: pkill -9 -f 'python main.py'"
    exit 1
else
    echo "✅ All bot processes stopped successfully"
fi
