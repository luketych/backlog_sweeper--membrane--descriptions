#!/bin/bash

# Create Backlog Sweeper Book (HTML version)
# This script generates a printable HTML book from the documentation

echo "📚 Backlog Sweeper Book Generator"
echo "================================="
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is required but not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

# Change to script directory and run the book generator
cd "$SCRIPT_DIR"
echo "📝 Generating HTML book from documentation..."
python3 create_book.py

echo ""
echo "✨ Done! Your HTML book is ready."
echo ""
echo "📖 To create a PDF:"
echo "   1. Open the HTML file in your browser"
echo "   2. Press Ctrl/Cmd + P to print"
echo "   3. Select 'Save as PDF' as the destination"
echo ""
echo "💡 The book includes print-optimized CSS for best results."