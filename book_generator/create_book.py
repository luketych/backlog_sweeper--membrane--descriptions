#!/usr/bin/env python3
"""
Create an HTML book from Backlog Sweeper documentation.
Uses CSS for print-friendly formatting that can be printed or saved as PDF.
"""

import os
import re
import shutil
from datetime import datetime
from pathlib import Path
import sys

class HTMLBookGenerator:
    def __init__(self, base_dir=None):
        if base_dir is None:
            # Default to parent of parent of book_generator (project root)
            self.base_dir = Path(__file__).parent.parent.parent
        else:
            self.base_dir = Path(base_dir)
        self.descriptions_dir = self.base_dir / "descriptions"
        self.pieces_dir = self.descriptions_dir / "_pieces"
        self.output = []
        self.toc_entries = []
        self.current_page = 1
        
    def add_page_break(self):
        """Add a page break for printing"""
        # Removed - we'll let content flow naturally
        pass
        
    def escape_html(self, text):
        """Escape HTML special characters while preserving whitespace"""
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        # Preserve spaces and newlines
        return text
        
    def markdown_to_html(self, markdown):
        """Convert markdown to HTML (basic conversion)"""
        html = markdown
        
        # Convert tables FIRST (before other processing)
        html = self.convert_tables(html)
        
        # Code blocks MUST be processed BEFORE other formatting to preserve content
        def format_code_block(match):
            lang = match.group(1) or ''
            code = match.group(2)
            # Escape HTML tags but preserve ALL whitespace and newlines
            code = code.replace('&', '&amp;')
            code = code.replace('<', '&lt;')
            code = code.replace('>', '&gt;')
            # Ensure newlines are preserved
            return f'<pre class="code-block"><code class="language-{lang}">{code}</code></pre>'
        
        html = re.sub(r'```(\w+)?\n(.*?)```', format_code_block, html, flags=re.DOTALL)
        
        # Headers - be more careful to only match actual markdown headers
        # (must be at start of line with space after #)
        html = re.sub(r'^#{6}\s+(.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
        html = re.sub(r'^#{5}\s+(.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
        html = re.sub(r'^#{4}\s+(.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        html = re.sub(r'^#{3}\s+(.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^#{2}\s+(.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^#{1}\s+(.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        
        # Bold and italic  
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
        
        # Inline code
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
        
        # Links
        html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)
        
        # Lists (improved to handle nested and numbered)
        html = self.convert_lists(html)
        
        # Blockquotes
        html = re.sub(r'^> (.+)$', r'<blockquote>\1</blockquote>', html, flags=re.MULTILINE)
        
        # Horizontal rules
        html = re.sub(r'^---+$', r'<hr>', html, flags=re.MULTILINE)
        
        # Paragraphs (improved logic - but don't touch content inside <pre> tags)
        lines = html.split('\n')
        processed = []
        in_block = False
        in_pre = False
        para = []
        
        for line in lines:
            # Check if we're entering or leaving a <pre> block
            if '<pre' in line:
                in_pre = True
                if para:
                    processed.append('<p>' + ' '.join(para) + '</p>')
                    para = []
                processed.append(line)
                continue
            elif '</pre>' in line:
                in_pre = False
                processed.append(line)
                continue
            
            # If we're inside a <pre> block, don't process the line
            if in_pre:
                processed.append(line)
                continue
                
            # Normal paragraph processing for non-pre content
            if line.strip().startswith('<'):
                if para:
                    processed.append('<p>' + ' '.join(para) + '</p>')
                    para = []
                processed.append(line)
                in_block = True
            elif line.strip() == '':
                if para:
                    processed.append('<p>' + ' '.join(para) + '</p>')
                    para = []
                in_block = False
            else:
                if not in_block:
                    para.append(line)
                else:
                    processed.append(line)
                    
        if para:
            processed.append('<p>' + ' '.join(para) + '</p>')
        
        html = '\n'.join(processed)
        
        return html
    
    def convert_tables(self, text):
        """Convert markdown tables to HTML"""
        lines = text.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Check if this looks like a table header
            if '|' in line and i + 1 < len(lines) and '|' in lines[i + 1] and '-' in lines[i + 1]:
                # Start of a table
                table_html = ['<table>']
                
                # Process header
                headers = [cell.strip() for cell in line.split('|')[1:-1]]
                table_html.append('<thead><tr>')
                for header in headers:
                    # Process formatting in header cells
                    header = re.sub(r'`([^`]+)`', r'<code>\1</code>', header)
                    header = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', header)
                    table_html.append(f'<th>{header}</th>')
                table_html.append('</tr></thead>')
                
                # Skip separator line
                i += 2
                
                # Process body rows
                table_html.append('<tbody>')
                while i < len(lines) and '|' in lines[i]:
                    cells = [cell.strip() for cell in lines[i].split('|')[1:-1]]
                    if cells:  # Skip empty rows
                        table_html.append('<tr>')
                        for cell in cells:
                            # Process formatting in table cells (handle escaped backticks too)
                            cell = re.sub(r'`([^`]+)`', r'<code>\1</code>', cell)
                            cell = re.sub(r'\\`([^`]+)\\`', r'<code>\1</code>', cell)  # Handle escaped
                            cell = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', cell)
                            cell = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', cell)
                            table_html.append(f'<td>{cell}</td>')
                        table_html.append('</tr>')
                    i += 1
                table_html.append('</tbody>')
                table_html.append('</table>')
                
                result.append('\n'.join(table_html))
            else:
                result.append(line)
                i += 1
        
        return '\n'.join(result)
    
    def convert_lists(self, html):
        """Convert markdown lists to HTML (handles nested)"""
        lines = html.split('\n')
        result = []
        list_stack = []
        
        for line in lines:
            # Count leading spaces for nesting level
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            
            # Check for unordered list
            if stripped.startswith('- ') or stripped.startswith('* '):
                level = indent // 2
                content = stripped[2:]
                
                # Manage list stack
                while len(list_stack) > level + 1:
                    result.append('</ul>')
                    list_stack.pop()
                
                if len(list_stack) <= level:
                    result.append('<ul>')
                    list_stack.append('ul')
                
                result.append(f'<li>{content}</li>')
                
            # Check for ordered list
            elif re.match(r'^\d+\.\s', stripped):
                level = indent // 2
                content = re.sub(r'^\d+\.\s', '', stripped)
                
                # Manage list stack
                while len(list_stack) > level + 1:
                    tag = list_stack.pop()
                    result.append(f'</{tag}>')
                
                if len(list_stack) <= level or (len(list_stack) > level and list_stack[-1] != 'ol'):
                    if list_stack and list_stack[-1] == 'ul':
                        result.append('</ul>')
                        list_stack.pop()
                    result.append('<ol>')
                    list_stack.append('ol')
                
                result.append(f'<li>{content}</li>')
            else:
                # Close all open lists
                while list_stack:
                    tag = list_stack.pop()
                    result.append(f'</{tag}>')
                result.append(line)
        
        # Close any remaining open lists
        while list_stack:
            tag = list_stack.pop()
            result.append(f'</{tag}>')
        
        return '\n'.join(result)
        
    def add_html_header(self):
        """Add HTML document header with CSS"""
        self.output.append('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Backlog Sweeper - Complete Documentation</title>
    <link rel="stylesheet" href="book-print.css">
    <style>
        /* Additional inline styles for immediate use */
        :root {
            --page-padding: 1in;
            --page-width: 8.5in;
            --min-height: 10in;
        }
        
        body {
            font-family: Georgia, "Times New Roman", serif;
            line-height: 1.6;
            max-width: var(--page-width);
            margin: 0 auto;
            padding: 0.5in;
            background: #f9f9f9;
        }
        
        .page {
            background: white;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
            padding: var(--page-padding);
            margin-bottom: 0.5in;
            /* Removed min-height to allow natural flow */
        }
        
        .chapter-title {
            /* Chapter titles are prominent but don't force page breaks */
            margin-top: 2em;
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 0.5em;
        }
        
        .title-page, .toc-page {
            /* Only title and TOC get their own pages */
            page-break-after: always;
        }
        
        .document-section {
            margin: 2em 0;
        }
        
        .document-section h2 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 0.5em;
            margin-top: 1.5em;
        }
        
        .doc-meta {
            font-size: 0.9em;
            color: #7f8c8d;
            margin: 0.5em 0 1em 0;
        }
        
        hr.document-separator {
            margin: 3em 0;
            border: none;
            border-top: 1px dotted #bdc3c7;
        }
        
        /* Margin controls */
        .margin-controls {
            position: fixed;
            top: 10px;
            right: 10px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 1000;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        
        .margin-controls h4 {
            margin: 0 0 10px 0;
            font-size: 14px;
        }
        
        .margin-controls label {
            display: block;
            margin: 8px 0;
            font-size: 12px;
        }
        
        .margin-controls input[type="range"] {
            width: 150px;
            margin-left: 10px;
        }
        
        .margin-controls input[type="number"] {
            width: 50px;
            margin-left: 5px;
        }
        
        .margin-controls button {
            margin-top: 10px;
            padding: 5px 10px;
            font-size: 12px;
            background: #3498db;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        
        .margin-controls button:hover {
            background: #2980b9;
        }
        
        .preset-buttons {
            margin-top: 10px;
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
        }
        
        .preset-btn {
            padding: 3px 8px;
            font-size: 11px;
            background: #ecf0f1;
            color: #2c3e50;
            border: 1px solid #bdc3c7;
            border-radius: 3px;
            cursor: pointer;
        }
        
        .preset-btn:hover {
            background: #d5dbdd;
        }
        
        @media print {
            @page {
                size: letter;
                margin: 0;
            }
            
            body {
                background: white;
                margin: 0;
                padding: 0;
                max-width: 100%;
            }
            
            .page {
                box-shadow: none;
                margin: 0;
                padding: var(--page-padding);
                page-break-after: always;
                page-break-inside: avoid;
                min-height: auto;
                max-width: 100%;
            }
            
            .page-break {
                page-break-after: always;
            }
            
            .no-print {
                display: none !important;
            }
            
            h1, h2, h3 {
                page-break-after: avoid;
            }
            
            pre, blockquote, table {
                page-break-inside: avoid;
            }
        }
        
        h1 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            font-size: 2em;
        }
        
        h2 {
            font-size: 1.5em;
            margin-top: 1.5em;
            margin-bottom: 0.5em;
        }
        
        h3 {
            font-size: 1.2em;
            margin-top: 1.2em;
            margin-bottom: 0.5em;
        }
        
        h4, h5, h6 {
            font-size: 1.1em;
            margin-top: 1em;
            margin-bottom: 0.5em;
        }
        
        h2 {
            color: #34495e;
            margin-top: 30px;
        }
        
        code {
            background: #f5f5f5;
            padding: 2px 4px;
            border-radius: 2px;
            font-family: 'Courier New', Consolas, monospace;
            font-size: 0.9em;
            color: #d14;
        }
        
        pre.code-block {
            background: #f8f8f8;
            border: 1px solid #e1e1e8;
            border-radius: 4px;
            padding: 8px 12px;
            overflow-x: auto;
            margin: 0.5em 0;
            line-height: 1.3;
            font-size: 0.85em;
            display: block;
            min-height: 0;
            max-height: none;
        }
        
        pre.code-block code {
            background: transparent;
            padding: 0;
            margin: 0;
            color: #333;
            font-size: 1em;
            display: block;
            white-space: pre !important;
            overflow-x: auto;
            font-family: 'Courier New', Consolas, 'Monaco', monospace;
            line-height: 1.3;
        }
        
        /* Syntax highlighting colors */
        .language-python code,
        .language-bash code,
        .language-yaml code,
        .language-javascript code {
            color: #333;
        }
        
        /* Better formatting for specific languages */
        @media screen {
            pre.code-block {
                background: linear-gradient(to bottom, #f8f8f8 0%, #f5f5f5 100%);
                box-shadow: inset 0 1px 2px rgba(0,0,0,0.1);
            }
            
            pre.code-block:hover {
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
        }
        
        @media print {
            pre.code-block {
                border: 1px solid #ccc;
                background: #fafafa !important;
                padding: 6px 10px !important;
                margin: 0.3em 0 !important;
            }
            
            /* Only avoid page break for larger code blocks */
            pre.code-block:has(code:nth-child(10)) {
                page-break-inside: avoid;
            }
            
            pre.code-block code {
                font-size: 8pt;
                line-height: 1.2;
                display: block !important;
            }
        }
        
        blockquote {
            border-left: 4px solid #3498db;
            padding-left: 15px;
            color: #555;
            font-style: italic;
        }
        
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }
        
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        
        th {
            background-color: #f2f2f2;
        }
        
        .toc {
            background: #f9f9f9;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }
        
        .toc a {
            text-decoration: none;
            color: #3498db;
        }
        
        .toc a:hover {
            text-decoration: underline;
        }
        
        .title-page {
            text-align: center;
            padding: 2in 0;
        }
        
        .title-page h1 {
            font-size: 48px;
            border: none;
        }
        
        .title-page h2 {
            font-size: 24px;
            color: #555;
        }
    </style>
</head>
<body>
''')
        
    def add_html_footer(self):
        """Add HTML document footer"""
        self.output.append('''
    <div class="no-print margin-controls">
        <h4>📐 Adjust Margins</h4>
        <label>
            Page Padding:
            <input type="range" id="paddingSlider" min="0.25" max="2" step="0.25" value="1">
            <input type="number" id="paddingValue" min="0.25" max="2" step="0.25" value="1"> in
        </label>
        <label>
            Page Width:
            <input type="range" id="widthSlider" min="6" max="12" step="0.5" value="8.5">
            <input type="number" id="widthValue" min="6" max="12" step="0.5" value="8.5"> in
        </label>
        <label>
            Min Height:
            <input type="range" id="heightSlider" min="6" max="14" step="1" value="10">
            <input type="number" id="heightValue" min="6" max="14" step="1" value="10"> in
        </label>
        
        <div class="preset-buttons">
            <button class="preset-btn" onclick="setPreset('compact')">Compact</button>
            <button class="preset-btn" onclick="setPreset('normal')">Normal</button>
            <button class="preset-btn" onclick="setPreset('comfortable')">Comfortable</button>
            <button class="preset-btn" onclick="setPreset('print')">Print</button>
        </div>
        
        <button onclick="window.print()">🖨️ Print/PDF</button>
        <button onclick="toggleControls()">Hide</button>
    </div>
    
    <div class="no-print" style="text-align: center; padding: 20px; margin-top: 50px; border-top: 1px solid #ddd;">
        <p>Generated: ''' + datetime.now().strftime('%B %d, %Y') + '''</p>
        <button onclick="window.print()" style="padding: 10px 20px; font-size: 16px; background: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer;">
            Print / Save as PDF
        </button>
        <button onclick="toggleControls()" style="padding: 10px 20px; font-size: 16px; background: #27ae60; color: white; border: none; border-radius: 5px; cursor: pointer; margin-left: 10px;">
            Adjust Margins
        </button>
    </div>
    
    <script>
        // Get elements
        const paddingSlider = document.getElementById('paddingSlider');
        const paddingValue = document.getElementById('paddingValue');
        const widthSlider = document.getElementById('widthSlider');
        const widthValue = document.getElementById('widthValue');
        const heightSlider = document.getElementById('heightSlider');
        const heightValue = document.getElementById('heightValue');
        
        // Sync sliders with input fields
        paddingSlider.addEventListener('input', function() {
            paddingValue.value = this.value;
            updateStyles();
        });
        
        paddingValue.addEventListener('input', function() {
            paddingSlider.value = this.value;
            updateStyles();
        });
        
        widthSlider.addEventListener('input', function() {
            widthValue.value = this.value;
            updateStyles();
        });
        
        widthValue.addEventListener('input', function() {
            widthSlider.value = this.value;
            updateStyles();
        });
        
        heightSlider.addEventListener('input', function() {
            heightValue.value = this.value;
            updateStyles();
        });
        
        heightValue.addEventListener('input', function() {
            heightSlider.value = this.value;
            updateStyles();
        });
        
        // Update CSS variables and create dynamic print styles
        function updateStyles() {
            const padding = paddingValue.value + 'in';
            const width = widthValue.value + 'in';
            const height = heightValue.value + 'in';
            
            // Update CSS variables for screen
            document.documentElement.style.setProperty('--page-padding', padding);
            document.documentElement.style.setProperty('--page-width', width);
            document.documentElement.style.setProperty('--min-height', height);
            
            // Update or create print stylesheet
            let printStyle = document.getElementById('dynamic-print-styles');
            if (!printStyle) {
                printStyle = document.createElement('style');
                printStyle.id = 'dynamic-print-styles';
                document.head.appendChild(printStyle);
            }
            
            // Calculate actual page margins for print
            const pageMargin = Math.max(0.25, parseFloat(paddingValue.value) / 2);
            
            printStyle.textContent = `
                @media print {
                    @page {
                        size: letter;
                        margin: ${pageMargin}in;
                    }
                    
                    body {
                        margin: 0 !important;
                        padding: 0 !important;
                        max-width: 100% !important;
                    }
                    
                    .page {
                        padding: ${paddingValue.value * 0.5}in !important;
                        margin: 0 !important;
                        max-width: 100% !important;
                        min-height: auto !important;
                    }
                    
                    .title-page, .toc-page {
                        page-break-after: always !important;
                    }
                    
                    .chapter-title {
                        /* Don't force page breaks for chapters in compact mode */
                        margin-top: ${paddingValue.value < 1 ? '1em' : '2em'};
                    }
                    
                    .document-section {
                        page-break-inside: avoid;
                    }
                    
                    hr.document-separator {
                        display: none;
                    }
                    
                    /* Reduce spacing for compact mode */
                    ${paddingValue.value < 0.75 ? `
                        h1 { margin-top: 0.5em !important; margin-bottom: 0.3em !important; }
                        h2 { margin-top: 0.4em !important; margin-bottom: 0.2em !important; }
                        h3 { margin-top: 0.3em !important; margin-bottom: 0.2em !important; }
                        p { margin-bottom: 0.5em !important; }
                        pre { padding: 0.3em !important; margin: 0.5em 0 !important; }
                    ` : ''}
                    
                    /* Ultra-compact mode adjustments */
                    ${paddingValue.value <= 0.5 ? `
                        body { font-size: 10pt !important; }
                        h1 { font-size: 16pt !important; }
                        h2 { font-size: 14pt !important; }
                        h3 { font-size: 12pt !important; }
                        .page { line-height: 1.4 !important; }
                    ` : ''}
                }
            `;
            
            // Save to localStorage
            localStorage.setItem('book-padding', paddingValue.value);
            localStorage.setItem('book-width', widthValue.value);
            localStorage.setItem('book-height', heightValue.value);
        }
        
        // Preset configurations
        function setPreset(preset) {
            switch(preset) {
                case 'compact':
                    paddingSlider.value = paddingValue.value = 0.5;
                    widthSlider.value = widthValue.value = 7;
                    heightSlider.value = heightValue.value = 8;
                    break;
                case 'normal':
                    paddingSlider.value = paddingValue.value = 1;
                    widthSlider.value = widthValue.value = 8.5;
                    heightSlider.value = heightValue.value = 10;
                    break;
                case 'comfortable':
                    paddingSlider.value = paddingValue.value = 1.5;
                    widthSlider.value = widthValue.value = 9;
                    heightSlider.value = heightValue.value = 11;
                    break;
                case 'print':
                    paddingSlider.value = paddingValue.value = 0.75;
                    widthSlider.value = widthValue.value = 8.5;
                    heightSlider.value = heightValue.value = 11;
                    break;
            }
            updateStyles();
        }
        
        // Toggle controls visibility
        function toggleControls() {
            const controls = document.querySelector('.margin-controls');
            if (controls.style.display === 'none') {
                controls.style.display = 'block';
            } else {
                controls.style.display = 'none';
            }
        }
        
        // Load saved preferences
        window.addEventListener('load', function() {
            const savedPadding = localStorage.getItem('book-padding');
            const savedWidth = localStorage.getItem('book-width');
            const savedHeight = localStorage.getItem('book-height');
            
            if (savedPadding) {
                paddingSlider.value = paddingValue.value = savedPadding;
            }
            if (savedWidth) {
                widthSlider.value = widthValue.value = savedWidth;
            }
            if (savedHeight) {
                heightSlider.value = heightValue.value = savedHeight;
            }
            
            if (savedPadding || savedWidth || savedHeight) {
                updateStyles();
            }
        });
    </script>
</body>
</html>''')
        
    def add_title_page(self):
        """Create the book's title page"""
        self.output.append('<div class="page title-page">')  # Removed chapter-page
        self.output.append('<h1>BACKLOG SWEEPER</h1>')
        self.output.append('<h2>Complete Documentation Guide</h2>')
        self.output.append('<h3>A Piecemeal Task Management System</h3>')
        self.output.append('<hr>')
        self.output.append(f'<p><strong>Generated:</strong> {datetime.now().strftime("%B %d, %Y")}</p>')
        self.output.append('<p><strong>Version:</strong> 1.0</p>')
        self.output.append('<hr>')
        self.output.append('<p><em>This book contains the complete documentation for the Backlog Sweeper system, ')
        self.output.append('organized for sequential reading and easy reference.</em></p>')
        self.output.append('</div>')
        self.output.append('<div class="page-break"></div>')  # Explicit page break after title</
        
    def add_table_of_contents(self):
        """Create table of contents"""
        self.output.append('<div class="page toc-page">')  # Changed from chapter-page
        self.output.append('<h1>Table of Contents</h1>')
        self.output.append('<div class="toc" id="toc">')
        # Placeholder for TOC
        self.output.append('<!-- TOC_PLACEHOLDER -->')
        self.output.append('</div>')
        self.output.append('</div>')
        self.output.append('<div class="page-break"></div>')  # Explicit page break after TOC
        
    def read_file(self, filepath):
        """Read a markdown file"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            return f"*File not found: {filepath}*\n"
            
    def process_document(self, doc_id, doc_name, section_name, chapter_num, doc_num):
        """Process a single document and add it to the book"""
        filepath = self.pieces_dir / doc_id / f"{doc_name}.md"
        
        # Don't start new pages for each document - let them flow
        self.output.append('<div class="document-section">')
        
        # Add document header
        anchor = f"{doc_name}-{doc_id}".lower()
        self.output.append(f'<h2 id="{anchor}">{chapter_num}.{doc_num} {doc_name.replace("_", " ").title()}</h2>')
        self.output.append(f'<p class="doc-meta"><em>Document ID: {doc_id}</em></p>')
        
        # Add TOC entry
        self.toc_entries.append(f'<li><a href="#{anchor}">{chapter_num}.{doc_num} {doc_name.replace("_", " ").title()}</a></li>')
        
        # Read and convert document content
        content = self.read_file(filepath)
        
        # Remove redundant title if it exists
        lines = content.split('\n')
        if lines and lines[0].startswith('#'):
            lines = lines[1:]
        content = '\n'.join(lines)
        
        # Convert markdown to HTML
        html_content = self.markdown_to_html(content)
        self.output.append(html_content)
        
        self.output.append('</div>')
        self.output.append('<hr class="document-separator">')
        
    def generate_book(self):
        """Generate the complete HTML book"""
        print("Generating HTML book...")
        
        # HTML header
        self.add_html_header()
        
        # Title page
        self.add_title_page()
        
        # Table of contents placeholder
        toc_start = len(self.output)
        self.add_table_of_contents()
        
        # Document structure
        documents = [
            # Part II: Understanding the System
            ("Part II: Understanding the System", [
                ("20250918232401", "SWEEP_CONCEPT"),
                ("20250918232400", "ARCHITECTURE"),
                ("20250918232402", "FOLDER_STRUCTURE"),
                ("20250918232405", "EXAMPLE_WORKFLOW"),
                ("20250918232403", "CLI_COMMANDS"),
                ("20250918232406", "PIECE_PATTERNS"),
            ]),
            
            # Part III: Building the System
            ("Part III: Building the System", [
                ("20250918232411", "IMPLEMENTATION_GUIDE"),
                ("20250918232412", "RISK_MITIGATION"),
                ("20250918232413", "TESTING_STRATEGY"),
                ("20250918232407", "LLM_INTEGRATION"),
                ("20250918232404", "BACKLOG_COMPATIBILITY"),
                ("20250918232410", "POML_TEMPLATES"),
            ]),
            
            # Part IV: Operating the System
            ("Part IV: Operating the System", [
                ("20250918232414", "MONITORING_OPERATIONS"),
                ("20250918232408", "TROUBLESHOOTING"),
                ("20250918232409", "MIGRATION_GUIDE"),
            ]),
        ]
        
        # Process each part
        for part_num, (part_name, docs) in enumerate(documents, start=2):
            # Don't create a separate page for chapter titles - integrate them
            self.output.append(f'<div class="page" id="chapter{part_num}">')
            self.output.append(f'<h1 class="chapter-title">{part_name}</h1>')
            
            # Add chapter TOC entry
            self.toc_entries.append(f'<h2><a href="#chapter{part_num}">{part_name}</a></h2>')
            
            # Process all documents in this part immediately after chapter title
            for doc_num, (doc_id, doc_name) in enumerate(docs, start=1):
                print(f"  Processing {doc_name}...")
                self.process_document(doc_id, doc_name, part_name, part_num, doc_num)
            
            self.output.append('</div>')  # Close chapter page
        
        # Insert actual TOC
        toc_html = '<ul>' + ''.join(self.toc_entries) + '</ul>'
        for i, line in enumerate(self.output):
            if '<!-- TOC_PLACEHOLDER -->' in line:
                self.output[i] = line.replace('<!-- TOC_PLACEHOLDER -->', toc_html)
                break
        
        # HTML footer
        self.add_html_footer()
        
        # Write output
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / "backlog_sweeper_book.html"
        with open(output_path, 'w') as f:
            f.write('\n'.join(self.output))
        
        # Copy CSS file to output directory with standard name
        css_source = Path(__file__).parent / "css_to_use.css"
        css_dest = output_dir / "book-print.css"
        if css_source.exists():
            shutil.copy2(css_source, css_dest)
            
        print(f"\n✅ HTML book generated: {output_path}")
        print("\n📖 To read or print:")
        print(f"   1. Open {output_path} in your browser")
        print("   2. Use Print → Save as PDF for a PDF version")
        print("   3. Or click the 'Print / Save as PDF' button at the bottom")
        
        return output_path

def main():
    generator = HTMLBookGenerator()
    output_path = generator.generate_book()
    
    # Offer to open in browser
    import platform
    if platform.system() == 'Darwin':  # macOS
        import subprocess
        response = input("\nOpen in browser? (y/n): ")
        if response.lower() == 'y':
            subprocess.run(['open', str(output_path)])
    
if __name__ == "__main__":
    main()