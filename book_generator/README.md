# Book Generator

This directory contains tools to generate a printable HTML book from the Backlog Sweeper documentation.

## 📚 What It Does

The book generator creates a beautifully formatted HTML document that:
- Can be viewed in any web browser
- Prints perfectly to paper or PDF
- Includes a table of contents with clickable links
- Uses professional typography and layout
- Works with all emojis and special characters

## 🚀 Quick Start

### Generate the Book

```bash
./create_book.sh
```

Or directly with Python:

```bash
python3 create_book.py
```

### Output

The generator creates `output/backlog_sweeper_book.html` containing:
- Title page with project information
- Interactive table of contents
- All documentation organized by sections
- Print-optimized formatting
- Button to print/save as PDF

## 📄 Creating a PDF

### From Browser (Recommended)

1. Open `output/backlog_sweeper_book.html` in your browser
2. Click the "Print / Save as PDF" button at the bottom
3. Or press `Ctrl/Cmd + P`
4. Choose "Save as PDF" as destination
5. Adjust settings if needed:
   - Paper size: Letter or A4
   - Margins: Default or None (CSS handles margins)
   - Background graphics: Optional (for colors)

### Browser Tips

**Chrome/Edge:**
- Best PDF generation quality
- Preserves all links and formatting
- Respects CSS print styles perfectly

**Firefox:**
- Good alternative
- May need to enable "Print backgrounds"

**Safari:**
- Works well on macOS
- Use "Export as PDF" from File menu

## 🖨️ Print Settings

For best results when printing:

### Paper Settings
- **Size**: Letter (8.5" × 11") or A4
- **Orientation**: Portrait
- **Double-sided**: Yes (flip on long edge)

### Margins
- **Top/Bottom**: 1 inch
- **Left/Right**: 1 inch
- **Binding**: Additional 0.5 inch on left (if binding)

### Binding Options
- **Spiral binding**: Good for reference use
- **Perfect binding**: Professional book appearance
- **3-ring binder**: Easy to update sections

## 📁 Files

- `create_book.py` - Main Python script that generates HTML book
- `create_book.sh` - Shell wrapper for easy execution
- `css_to_use.css` - Source CSS styles for the book
- `output/` - Directory containing generated book
  - `backlog_sweeper_book.html` - Generated HTML book
  - `book-print.css` - Copy of CSS (from css_to_use.css)

## 🎨 Customization

### Modify Content Order

Edit the `documents` list in `create_book.py`:

```python
documents = [
    ("Part II: Understanding the System", [
        ("20250918232401", "SWEEP_CONCEPT"),
        # Add or reorder documents here
    ]),
    # Add more parts...
]
```

### Adjust Page Estimates

Change the characters-per-page estimate (line 101):
```python
estimated_pages = max(1, len(content) // 3000)  # Adjust 3000
```

### Custom Styling

Use `book-print.css` with HTML export for custom print styles.

## 🔧 Troubleshooting

### "File not found" errors
- Ensure you're running from the `book_generator` directory
- Check that all documentation files exist in `_pieces/`

### PDF conversion fails
- Install pandoc: `brew install pandoc` (macOS)
- Try simpler conversion without XeLaTeX
- Use online converter as fallback

### Page breaks not working
- Different markdown processors handle page breaks differently
- PDF converters generally respect the `<div>` page break tags
- For printing from browser, use "Print Preview" to verify

## 📈 Book Statistics

After generation, you'll see:
- Total estimated pages
- Processing status for each document
- Location of generated files

## 💡 Tips

1. **Regular Updates**: Regenerate the book after documentation changes
2. **Version Control**: Consider dating your printed copies
3. **Digital Backup**: Keep PDF versions for searchable reference
4. **Customization**: Modify appendices for your team's specific needs

## 🤝 Contributing

To improve the book generator:
1. Test with different markdown processors
2. Add new appendix sections
3. Improve page number estimation
4. Add support for diagrams/images

---

*The book generator is part of the Backlog Sweeper documentation system.*