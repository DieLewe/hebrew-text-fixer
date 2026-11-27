# Hebrew Text Fixer for Affinity Canvas

A cross-platform application (Linux, Windows, macOS) that fixes Hebrew text direction issues for use with Affinity Canvas 3, which doesn't handle Hebrew text correctly.

## Problem

Affinity Canvas 3 reverses Hebrew text, making it appear backwards. Additionally, nikud (vowel marks) get misplaced. This tool fixes both issues by:

1. **Reversing individual Hebrew words** to fix character order
2. **Reversing word order** so Affinity displays the correct sequence
3. **Stripping nikud marks** because Affinity Canvas does not properly render Unicode combining characters

## Features

- ✅ Reverses Hebrew words individually
- ✅ Reverses word order for Affinity Canvas compatibility
- ✅ **Strips nikud (vowel marks) before processing** (see Limitations)
- ✅ Supports multiple file formats: TXT, DOCX, ODT, RTF
- ✅ Preserves document formatting when possible
- ✅ Simple drag-and-drop GUI interface (Linux/Windows/macOS)
- ✅ **CLI mode for headless/Linux server use**

## Installation

### Prerequisites

- Python 3.8 or later
- PyQt5 (for GUI mode)

### Setup

1. Clone or download this repository

2. Create and activate a virtual environment (recommended):

   **Linux/macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows:**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

### CLI Mode (Recommended for Linux)

```bash
# Fix a TXT file
python hebrew_fixer.py --input file.txt --output fixed.txt

# Fix a DOCX file
python hebrew_fixer.py --input file.docx --output fixed.docx

# Fix an ODT (LibreOffice) file
python hebrew_fixer.py --input file.odt --output fixed.odt

# Fix an RTF file (outputs as TXT)
python hebrew_fixer.py --input file.rtf --output fixed.txt

# Output to default location (input filename with _fixed suffix)
python hebrew_fixer.py --input file.txt

# Don't reverse Hebrew (output as-is)
python hebrew_fixer.py --input file.txt --output fixed.txt --no-reverse
```

### GUI Mode on Linux

#### Option 1: Run from terminal

```bash
cd /home/noah/HebrewRTLFixer/hebrew-text-fixer
source .venv/bin/activate
python hebrew_fixer.py
```

#### Option 2: Install desktop icon

```bash
cd /home/noah/HebrewRTLFixer/hebrew-text-fixer/desktop-launchers
chmod +x install-desktop-icon.sh
./install-desktop-icon.sh
```

This will:
1. Create a desktop entry in `~/.local/share/applications/`
2. Ask if you want a shortcut on your Desktop

After installing, you can launch "Hebrew Text Fixer" from your applications menu or click the desktop icon.

#### Option 3: Run the launcher script directly

```bash
/home/noah/HebrewRTLFixer/hebrew-text-fixer/desktop-launchers/run-gui.sh
```

### Using the Application

1. **Open File**: Click "📂 Open File..." and browse to your document (TXT, DOCX, ODT, or RTF)
2. **Preview**: The processed text will appear in the preview window with Hebrew words reversed
3. **Toggle**: Uncheck "Reverse Hebrew words" to see the original text
4. **Copy to Clipboard**: Click the green "Copy to Clipboard" button
5. **Use in Affinity**: Paste (Ctrl+V) into Affinity Canvas

1. **Open File**: Click "📂 Open File..." and select your document (TXT, DOCX, ODT, or RTF)
2. **Preview**: The processed text will appear in the preview window
3. **Toggle**: Uncheck "Reverse Hebrew words" to see the original text
4. **Copy to Clipboard**: Click the green "Copy to Clipboard" button
5. **Use in Affinity**: Paste (Ctrl+V) into Affinity Canvas 3

## Example

**Original Hebrew text:**
```
שָׁלוֹם עוֹלָם טוֹב
```

**After processing (ready for Affinity Canvas):**
```
בוט םלוש םולש
```

**Result in Affinity Canvas:**
When you paste the processed text into Affinity Canvas, it will reverse it again, displaying the correct text: "שָׁלוֹם עוֹלָם טוֹב"

The tool does a "double reversal" - reversing both individual words AND word order - so that when Affinity Canvas reverses it, you get the correct result.

## Supported Formats

| Format | Input | Output | Notes |
|--------|-------|--------|-------|
| **TXT** | ✅ | ✅ | Plain text files (UTF-8 encoding) |
| **DOCX** | ✅ | ✅ | Microsoft Word documents (preserves formatting) |
| **ODT** | ✅ | ✅ | LibreOffice/OpenDocument Text (preserves formatting) |
| **RTF** | ✅ | ✅ (as TXT) | RTF strips to plain text, then processes |

## Technical Details

The application uses:
- **PyQt5**: GUI framework (optional, for GUI mode)
- **python-docx**: DOCX file handling
- **odfpy**: ODT file handling (LibreOffice format)
- **regex**: Unicode-aware Hebrew text processing

### How It Works

1. Identifies Hebrew text using Unicode properties
2. Groups Hebrew text into phrases (contiguous Hebrew sections)
3. For each phrase:
   - Strips nikud (vowel marks) from each word
   - Extracts individual words
   - Reverses each word
   - Reverses the order of words in the phrase
4. Preserves all non-Hebrew text and spacing unchanged

This "double reversal" compensates for Affinity Canvas's incorrect Hebrew handling.

## Building from Source

### Build Standalone Executable (Linux)

```bash
pip install pyinstaller
pyinstaller --clean hebrew_fixer.spec
```

### Build Standalone Executable (Windows)

```powershell
pip install pyinstaller
pyinstaller --clean hebrew_fixer.spec
```

### Build Windows Installer

1. Download and install [Inno Setup](https://jrsoftware.org/isdl.php)

2. Build using the provided script:
   ```powershell
   .\build.ps1
   ```

3. Or build manually:
   ```powershell
   & "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
   ```

4. The installer will be in `installer\HebrewTextFixer-Setup-v1.0.exe`

## Troubleshooting

### "python-docx not installed" error
```bash
pip install python-docx
```

### "odfpy not installed" error
```bash
pip install odfpy
```

### "PyQt5 not installed" error (GUI mode)
```bash
pip install PyQt5
```

### Font not displaying correctly
Install a Hebrew font like:
- David
- Frank Ruehl
- Ezra SIL (free)

### Virtual environment not activating (Linux)
```bash
source .venv/bin/activate
```

### Virtual environment not activating (Windows)
If script execution is disabled:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Limitations

### ⚠️ Nikud (Vowel Marks) Not Supported

**Nikud marks cannot be preserved when processing text for Affinity Canvas.**

Affinity Canvas does not properly support Unicode combining characters (category `Mn`). When Hebrew text with nikud is pasted into Affinity Canvas:

- The nikud marks appear as separate characters instead of combining with their base letter
- Nikud may appear to the left, right, or above the base letter instead of below it
- No Unicode control character or directional marker can fix this rendering issue

**Why this happens:**
- Hebrew nikud are Unicode combining diacritical marks that rely on proper RTL text rendering
- Affinity Canvas treats Hebrew text as LTR, breaking the combining character behavior
- Precomposed Unicode forms (U+FB1D-U+FB4F) only exist for ligatures and dagesh marks, not vowel points
- There is no Unicode sequence that forces proper combining behavior in an LTR context

**Workaround:**
- The tool strips nikud before processing, so you'll get clean Hebrew text without vowel marks
- You can manually add nikud in Affinity Canvas after pasting if needed

### ⚠️ Affinity Canvas Rendering Limitations

- Text may appear spaced out or with individual characters rendered separately
- Complex Hebrew forms (final forms, ligatures) may not render correctly
- Font support may be limited for some Hebrew characters

### ⚠️ Platform-Specific Issues

- **Linux**: Requires X11 or Wayland display server for GUI mode
- **Windows**: May require setting execution policy for PowerShell scripts
- **macOS**: PyQt5 installation may require additional dependencies

## License

This project is free to use for personal and commercial purposes.

## Contributing

Suggestions and improvements welcome! Please test with various Hebrew texts including:
- Modern Hebrew (without nikud)
- Mixed Hebrew and English text

Note: Biblical Hebrew with nikud cannot be preserved due to Affinity Canvas limitations.

## Credits

Created to solve Hebrew text direction issues in Affinity Canvas 3.
