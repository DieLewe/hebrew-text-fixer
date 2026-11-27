"""
Hebrew Text Fixer for Affinity Canvas
Reverses Hebrew words while preserving nikud attachment to base letters.

NOTE: Nikud (vowel marks) are combining characters in Unicode. Affinity Canvas
does not properly render combining characters for Hebrew, so nikud marks may 
appear on the wrong side. The best we can do is keep nikud attached to their
original base letters without manipulation.

Usage:
    GUI mode:  python hebrew_fixer.py
    CLI mode:  python hebrew_fixer.py --input file.txt --output fixed.txt --format txt
    CLI mode:  python hebrew_fixer.py --input file.docx --output fixed.docx --format docx
    CLI mode:  python hebrew_fixer.py --input file.odt --output fixed.odt --format odt
    CLI mode:  python hebrew_fixer.py --input file.rtf --output fixed.txt --format txt
"""
import sys
import os
import argparse
import unicodedata
import regex


# --- Hebrew text processing ---

def reverse_hebrew_word(word: str) -> str:
    """
    Reverse a single Hebrew word.
    
    Nikud is stripped before calling this function.
    
    Args:
        word: A single Hebrew word (no spaces)
    
    Returns:
        The reversed word
    """
    word = unicodedata.normalize("NFC", word)
    units = regex.findall(r'\p{Hebrew}', word, flags=regex.UNICODE)
    if not units:
        return word
    return "".join(reversed(units))

def strip_nikud(text: str) -> str:
    """Remove nikud (vowel marks) from Hebrew text."""
    result = []
    for ch in text:
        if unicodedata.category(ch) != "Mn":
            result.append(ch)
    return "".join(result)

def process_text(text: str, do_reverse: bool = True) -> str:
    """
    Process text by reversing Hebrew words AND word order for Affinity Canvas.
    
    Nikud marks are removed before processing.
    Affinity Canvas does not properly render combining characters for Hebrew.
    
    Args:
        text: Input text containing Hebrew and possibly other languages
        do_reverse: Whether to reverse Hebrew words (for preview toggle)
    
    Returns:
        Processed text with Hebrew words and word order reversed
    """
    if not do_reverse:
        return text
    
    hebrew_phrase_pattern = regex.compile(
        r'((?:\p{Hebrew}[\p{Hebrew}\s]*)+)',
        flags=regex.UNICODE
    )
    
    def process_phrase(match):
        phrase = match.group(1)
        hebrew_word_pattern = regex.compile(r'(\p{Hebrew}[\p{Hebrew}]*)', flags=regex.UNICODE)
        words = hebrew_word_pattern.findall(phrase)
        
        if not words:
            return phrase
        
        reversed_words = [reverse_hebrew_word(strip_nikud(word)) for word in words]
        reversed_words = reversed_words[::-1]
        
        spaces = regex.split(r'\p{Hebrew}[\p{Hebrew}]*', phrase, flags=regex.UNICODE)
        spaces = [s for s in spaces if s]
        
        result = []
        for i, word in enumerate(reversed_words):
            result.append(word)
            if i < len(spaces):
                result.append(spaces[min(i, len(spaces)-1)])
        
        return ''.join(result)
    
    return hebrew_phrase_pattern.sub(process_phrase, text)


# --- RTF helper ---

def strip_rtf(rtf_text: str) -> str:
    """
    Strip RTF markup to extract plain text.
    Handles common RTF constructs: braces, escapes, control words, symbols.
    
    Args:
        rtf_text: Raw RTF content
    
    Returns:
        Plain text extracted from RTF
    """
    result = []
    i = 0
    in_group = 0
    control_word = ""
    is_escape = False
    digit_buffer = ""
    found_backslash = ""
    
    while i < len(rtf_text):
        ch = rtf_text[i]
        
        if ch == '\\' and not found_backslash:
            found_backslash = True
            control_word = ""
            digit_buffer = ""
            i += 1
            continue
        
        if found_backslash:
            if ch.isalpha():
                control_word += ch
                i += 1
                while i < len(rtf_text) and rtf_text[i].isdigit():
                    digit_buffer += rtf_text[i]
                    i += 1
                if i < len(rtf_text) and rtf_text[i] == ' ':
                    param = int(digit_buffer) if digit_buffer else None
                    if control_word in ('par', 'sep'):
                        result.append('\n')
                        found_backslash = False
                        control_word = ""
                        digit_buffer = ""
                        i += 1
                    elif control_word == 'tab':
                        result.append('\t')
                        found_backslash = False
                        control_word = ""
                        digit_buffer = ""
                        i += 1
                    _PARAM_CONTROL_WORDS = frozenset([
                        'fromansi', 'frompa', 'fromuc', 'ulemqr', 'ulemhr', 'fs', 'f', 'fam',
                        'ansi', 'ansicpg', 'deffch', 'deffchpr', 'deffchprn', 'fe', 'fbidis',
                        'fbidisn', 'fcharset', 'fprq', 'fontcharset', 'fonttbl', 'htmldrft',
                        'htmautsp', 'htmlrtf', 'htmlrtf-private', 'htmlrtf0', 'htmlrtfsp',
                        'htmltpfa', 'linetagup', 'ltshpverttbl', 'mergeotherfmt', 'mstext12',
                        'oper', 'pgnconnect', 'pgncont', 'pgnstart', 'pgnycrr', 'plistexttab',
                        'prdbar', 'projaftn', 'projsn', 'projsup', 'project', 'projectn',
                        'qc', 'qcl', 'qr', 'readahead', 'shpverttbl', 'ssai', 'ssalt',
                        'ssaltln', 'stylesheet', 'svnextcn', 'svnid', 'svntocn', 'tc', 'uc',
                        'ud', 'ul', 'uldbl', 'uldblwd', 'uldwn', 'uldwncl', 'uldr', 'ulhv',
                        'ulnone', 'ulth', 'ulthcl', 'ulthpr', 'ulthpn', 'ulthprn', 'ulthpncl',
                        'ulthprncl', 'ulw', 'ulwb', 'ulwbdbl', 'ulwbdblg', 'ulwdblg', 'ulwn',
                        'uth', 'uthcl', 'uthpr', 'uthpn', 'uthpncl', 'uthprncl', 'vc',
                        'vmdglshp', 'vmlttxt', 'vt', 'vspp', 'papr', 'plain', 'loch',
                        'hich', 'mcf', 'deff', 'viewkind', 'utbl', 'udgb', 'cgrid', 'shd',
                        'tabcol', 'clvmrg', 'clwWidth', 'clxbdr', 'clfsx', 'clbrdr',
                    ])
                    if control_word.lower() in _PARAM_CONTROL_WORDS:
                        pass
                    elif control_word == 'insrsid':
                        pass
                    elif control_word == 'par':
                        pass
                    found_backslash = False
                    control_word = ""
                    digit_buffer = ""
                else:
                    if control_word == 'par':
                        result.append('\n')
                    elif control_word == 'tab':
                        result.append('\t')
                    found_backslash = False
                    control_word = ""
                    digit_buffer = ""
            elif ch == '{':
                in_group += 1
                found_backslash = False
                control_word = ""
                digit_buffer = ""
                i += 1
            elif ch == '}':
                in_group -= 1
                found_backslash = False
                control_word = ""
                digit_buffer = ""
                i += 1
            elif ch == '~':
                result.append(' ')
                found_backslash = False
                control_word = ""
                digit_buffer = ""
                i += 1
            elif ch == ' ':
                if is_escape:
                    result.append(' ')
                found_backslash = False
                control_word = ""
                digit_buffer = ""
                i += 1
            elif ch.isdigit():
                digit_buffer += ch
                i += 1
            else:
                if ch == '*' :
                    found_backslash = False
                    control_word = ""
                    digit_buffer = ""
                    i += 1
                elif ch in ("'", '"'):
                    if i + 1 < len(rtf_text):
                        result.append(rtf_text[i + 1])
                        i += 2
                    else:
                        i += 1
                else:
                    result.append(ch)
                    found_backslash = False
                    control_word = ""
                    digit_buffer = ""
                    i += 1
        elif ch == '{':
            in_group += 1
            i += 1
        elif ch == '}':
            in_group -= 1
            i += 1
        else:
            if in_group > 0:
                result.append(ch)
            i += 1
    
    return "".join(result)


# --- File loading ---

def load_plain_text(path: str) -> str:
    """Load text from various file formats."""
    ext = os.path.splitext(path)[1].lower()
    
    if ext == ".txt":
        with open(path, encoding="utf-8") as f:
            return f.read()
    
    elif ext == ".docx":
        try:
            from docx import Document
        except ImportError:
            raise ImportError("python-docx not installed. Install with: pip install python-docx")
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    
    elif ext == ".odt":
        try:
            from odf.opendocument import load
            from odf.text import P, Span
        except ImportError:
            raise ImportError("odfpy not installed. Install with: pip install odfpy")
        doc = load(path)
        lines = []
        for p in doc.getElementsByType(P):
            txt = ""
            for c in p.childNodes:
                if hasattr(c, 'data'):
                    txt += c.data
                elif isinstance(c, Span) and c.firstChild:
                    txt += c.firstChild.data
            lines.append(txt)
        return "\n".join(lines)
    
    elif ext == ".rtf":
        with open(path, encoding="utf-8") as f:
            rtf_content = f.read()
        return strip_rtf(rtf_content)
    
    else:
        raise ValueError(f"Unsupported file format: {ext}")


# --- File saving ---

def save_plain_text(text: str, path: str):
    """Save text to a plain text file."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def process_docx(in_path: str, out_path: str, do_reverse: bool):
    """Process DOCX file while preserving all formatting."""
    try:
        from docx import Document
        from docx.oxml.ns import qn
    except ImportError:
        raise ImportError("python-docx not installed")
    
    src = Document(in_path)
    
    for para in src.paragraphs:
        para.paragraph_format.right_to_left = True
        
        for run in para.runs:
            processed_text = process_text(run.text, do_reverse)
            run.text = processed_text
            
            rPr = run._r.get_or_add_rPr()
            bidi = None
            for child in rPr:
                if child.tag.endswith('bidi'):
                    bidi = child
                    break
            
            if bidi is None:
                from docx.oxml import OxmlElement
                bidi = OxmlElement('w:bidi')
                rPr.append(bidi)
            bidi.set(qn('w:val'), '1')
    
    src.save(out_path)


def process_odt(in_path: str, out_path: str, do_reverse: bool):
    """Process ODT file while preserving formatting."""
    try:
        from odf.opendocument import OpenDocumentText, load
        from odf.text import P, Span
        from odf.config import ODFNamespaceManager
    except ImportError:
        raise ImportError("odfpy not installed")
    
    src = load(in_path)
    dst = OpenDocumentText()
    
    for style in src.styles.childNodes:
        dst.styles.addElement(style)
    for astyle in src.automaticstyles.childNodes:
        dst.automaticstyles.addElement(astyle)
    
    for fface in src.fontfacedecls.childNodes:
        dst.fontfacedecls.addElement(fface)
    
    for p in src.getElementsByType(P):
        sty = p.getAttribute("stylename")
        newp = P(stylename=sty, directionality='rtl', justification='right')
        
        for c in p.childNodes:
            if hasattr(c, 'data'):
                text = process_text(c.data, do_reverse)
                newp.addText(text)
            elif isinstance(c, Span):
                t = c.firstChild.data if c.firstChild else ""
                sname = c.getAttribute("stylename")
                sp = Span(stylename=sname, text=process_text(t, do_reverse))
                newp.addElement(sp)
        
        dst.body.addElement(newp)
    
    dst.save(out_path)


def process_rtf_to_txt(in_path: str, out_path: str, do_reverse: bool):
    """Process RTF file by stripping markup, applying Hebrew fix, and saving as TXT."""
    raw_text = load_plain_text(in_path)
    processed = process_text(raw_text, do_reverse)
    save_plain_text(processed, out_path)


# --- GUI Application ---

def run_gui():
    """Run the GUI application."""
    try:
        from PyQt5.QtWidgets import (
            QApplication, QMainWindow, QWidget, QVBoxLayout,
            QPushButton, QTextEdit, QCheckBox, QComboBox,
            QLabel, QFileDialog, QMessageBox
        )
        from PyQt5.QtGui import QFont
        from PyQt5.QtCore import Qt
    except ImportError:
        print("PyQt5 is required for GUI mode. Install with: pip install PyQt5")
        print("Or use CLI mode: python hebrew_fixer.py --input file.txt --output fixed.txt --format txt")
        sys.exit(1)
    
    class HebrewFixerWindow(QMainWindow):
        """Main application window."""
        
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Hebrew Text Fixer for Affinity Canvas")
            self.resize(900, 700)
            
            self.input_path = None
            self.raw_text = ""
            self.do_reverse = True
            
            self._setup_ui()
        
        def _setup_ui(self):
            """Set up the user interface."""
            central = QWidget()
            layout = QVBoxLayout()
            
            title = QLabel("Hebrew Text Fixer for Affinity Canvas")
            title.setFont(QFont("Arial", 18, QFont.Bold))
            layout.addWidget(title)
            
            instructions = QLabel(
                "1. Open a file with Hebrew text\n"
                "2. The text is automatically reversed for Affinity Canvas\n"
                "3. Click 'Copy to Clipboard' and paste into Affinity\n\n"
                "Supported formats: TXT, DOCX, ODT, RTF\n\n"
                "NOTE: Nikud (vowel marks) may not render correctly in Affinity Canvas\n"
                "because it does not properly support Unicode combining characters."
            )
            instructions.setWordWrap(True)
            instructions.setFont(QFont("Arial", 10))
            layout.addWidget(instructions)
            
            btn_open = QPushButton("\U0001f4c2 Open File...")
            btn_open.clicked.connect(self.open_file)
            btn_open.setStyleSheet("QPushButton { font-size: 14px; padding: 8px; }")
            layout.addWidget(btn_open)
            
            self.cb_reverse = QCheckBox("Reverse Hebrew words (fix for Affinity Canvas)")
            self.cb_reverse.setChecked(True)
            self.cb_reverse.stateChanged.connect(self.on_reverse_changed)
            layout.addWidget(self.cb_reverse)
            
            self.editor = QTextEdit()
            self.editor.setReadOnly(True)
            self.editor.setFont(QFont("David", 14))
            self.editor.setLayoutDirection(Qt.RightToLeft)
            self.editor.setAlignment(Qt.AlignRight)
            self.editor.setPlaceholderText("Processed text will appear here after opening a file...")
            self.editor.setMinimumHeight(400)
            layout.addWidget(self.editor)
            
            self.btn_copy = QPushButton("\U0001f4cb Copy to Clipboard")
            self.btn_copy.clicked.connect(self.copy_to_clipboard)
            self.btn_copy.setEnabled(False)
            self.btn_copy.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    font-weight: bold;
                    font-size: 16px;
                    padding: 12px;
                    border-radius: 5px;
                }
                QPushButton:disabled {
                    background-color: #9E9E9E;
                }
            """)
            layout.addWidget(self.btn_copy)
            
            self.status_label = QLabel("Ready. Open a file to begin.")
            self.status_label.setFont(QFont("Arial", 9))
            layout.addWidget(self.status_label)
            
            central.setLayout(layout)
            self.setCentralWidget(central)
        
        def open_file(self):
            """Open and load a file, then automatically process the text."""
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Select File",
                "",
                "All Supported (*.txt *.docx *.odt *.rtf);;Text Files (*.txt);;Word Documents (*.docx);;OpenDocument (*.odt);;RTF Files (*.rtf)"
            )
            
            if not path:
                return
            
            try:
                self.raw_text = load_plain_text(path)
                self.input_path = path
                self.status_label.setText(f"Loaded: {os.path.basename(path)}")
                
                self.do_reverse = self.cb_reverse.isChecked()
                processed = process_text(self.raw_text, self.do_reverse)
                self.editor.setPlainText(processed)
                self.btn_copy.setEnabled(True)
                self.status_label.setText("Text processed! Click 'Copy to Clipboard' to copy.")
            except Exception as e:
                QMessageBox.critical(self, "Error Loading File", str(e))
                self.status_label.setText("Error loading file")
        
        def on_reverse_changed(self):
            """Re-process text when reverse checkbox is toggled."""
            if not self.raw_text:
                return
            
            self.do_reverse = self.cb_reverse.isChecked()
            processed = process_text(self.raw_text, self.do_reverse)
            self.editor.setPlainText(processed)
            self.status_label.setText("Text updated. Click 'Copy to Clipboard' to copy.")
        
        def copy_to_clipboard(self):
            """Copy the processed text to the clipboard."""
            clipboard = QApplication.clipboard()
            text = self.editor.toPlainText()
            clipboard.setText(text)
            self.status_label.setText("Copied to clipboard! Paste into Affinity Canvas.")
            QMessageBox.information(self, "Copied!",
                "The processed Hebrew text has been copied to the clipboard.\n\n"
                "In Affinity Canvas:\n"
                "1. Select your text frame\n"
                "2. Paste (Ctrl+V)\n"
                "3. If needed, set the text direction to RTL in the text panel")
        
        def save_output(self):
            """Save the processed text to a file."""
            fmt = self.format_cb.currentText()
            
            if fmt == "rtf":
                fmt = "txt"
            
            filters = {
                "txt": "Text Files (*.txt)",
                "docx": "Word Documents (*.docx)",
                "odt": "OpenDocument (*.odt)"
            }
            
            input_dir = os.path.dirname(self.input_path) if self.input_path else ""
            base, ext = os.path.splitext(os.path.basename(self.input_path))
            default_name = f"{base}_fixed{ext}"
            default_path = os.path.join(input_dir, default_name)
            
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Processed File",
                default_path,
                filters.get(fmt, "All Files (*.*)")
            )
            
            if not path:
                return
            
            if not path.lower().endswith(f".{fmt}"):
                path += f".{fmt}"
            
            try:
                if fmt == "txt":
                    save_plain_text(process_text(self.raw_text, self.do_reverse), path)
                
                elif fmt == "docx":
                    process_docx(self.input_path, path, self.do_reverse)
                
                elif fmt == "odt":
                    process_odt(self.input_path, path, self.do_reverse)
                
                QMessageBox.information(self, "Success", f"File saved successfully:\n{path}")
                self.status_label.setText(f"Saved: {os.path.basename(path)}")
            
            except Exception as e:
                QMessageBox.critical(self, "Error Saving File", str(e))
                self.status_label.setText("Error saving file")
    
    app = QApplication(sys.argv)
    window = HebrewFixerWindow()
    window.show()
    sys.exit(app.exec_())


# --- CLI Entry Point ---

def run_cli(args):
    """Run in CLI mode."""
    input_path = args.input
    output_path = args.output
    input_ext = os.path.splitext(input_path)[1].lower()
    output_ext = os.path.splitext(output_path)[1].lower()
    
    if not os.path.isfile(input_path):
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)
    
    do_reverse = not args.no_reverse
    
    try:
        raw_text = load_plain_text(input_path)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ImportError as e:
        print(f"Error: {e}")
        print("Install the required package:")
        if "python-docx" in str(e):
            print("  pip install python-docx")
        elif "odfpy" in str(e):
            print("  pip install odfpy")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading file: {e}")
        sys.exit(1)
    
    processed = process_text(raw_text, do_reverse)
    
    if output_ext == ".txt" or input_ext == ".rtf":
        save_plain_text(processed, output_path)
        print(f"Saved: {output_path}")
    elif output_ext == ".docx":
        process_docx(input_path, output_path, do_reverse)
        print(f"Saved: {output_path}")
    elif output_ext == ".odt":
        process_odt(input_path, output_path, do_reverse)
        print(f"Saved: {output_path}")
    else:
        print(f"Error: Unsupported output format: {output_ext}")
        print("Supported formats: .txt, .docx, .odt")
        sys.exit(1)


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(
            description="Hebrew Text Fixer for Affinity Canvas"
        )
        parser.add_argument(
            "--input", "-i",
            help="Path to input file (.txt, .docx, .odt, .rtf)"
        )
        parser.add_argument(
            "--output", "-o",
            help="Path to output file (default: input with _fixed suffix)"
        )
        parser.add_argument(
            "--format", "-f",
            choices=["txt", "docx", "odt"],
            help="Output format (default: infer from output extension)"
        )
        parser.add_argument(
            "--no-reverse",
            action="store_true",
            help="Don't reverse Hebrew text (output as-is)"
        )
        parser.add_argument(
            "--gui",
            action="store_true",
            help="Force GUI mode"
        )
        
        args = parser.parse_args()
        
        if args.gui:
            run_gui()
            return
        
        if not args.input:
            print("Running in GUI mode...")
            run_gui()
            return
        
        if not args.output:
            base, ext = os.path.splitext(args.input)
            args.output = f"{base}_fixed{ext}"
        
        run_cli(args)
    else:
        run_gui()


if __name__ == "__main__":
    main()
