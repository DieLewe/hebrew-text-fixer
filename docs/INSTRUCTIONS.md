# Hebrew Text Fixer - User Instructions

## Overview

The Hebrew Text Fixer is a Linux application that fixes Hebrew text direction issues when copying text into Affinity Canvas 3. Affinity Canvas reverses Hebrew text and misplaces nikud (vowel marks), so this tool compensates by:

1. Reversing individual Hebrew words
2. Reversing the order of words in each Hebrew phrase
3. **Stripping nikud (vowel marks) before processing** (see Limitations section)

## Installation

### 1. Install Dependencies

```bash
cd /home/noah/HebrewRTLFixer/hebrew-text-fixer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
python hebrew_fixer.py --gui
```

Or check PyQt5 is installed:
```bash
python -c "import PyQt5; print('PyQt5 OK')"
```

### 3. Install Desktop Icon (Optional)

```bash
cd desktop-launchers
sudo bash install-desktop-icon.sh
```

## Running the Application

### GUI Mode (Recommended)

```bash
cd /home/noah/HebrewRTLFixer/hebrew-text-fixer
source .venv/bin/activate
python hebrew_fixer.py
```

Or run the launcher script:
```bash
./desktop-launchers/run-gui.sh
```

### CLI Mode (Headless/Servers)

```bash
# Fix a TXT file
python hebrew_fixer.py --input file.txt --output fixed.txt

# Fix a DOCX file (preserves formatting)
python hebrew_fixer.py --input file.docx --output fixed.docx

# Fix an ODT file (preserves formatting)
python hebrew_fixer.py --input file.odt --output fixed.odt

# Fix an RTF file (outputs as TXT)
python hebrew_fixer.py --input file.rtf --output fixed.txt

# Disable reversal (output Hebrew as-is)
python hebrew_fixer.py --input file.txt --output fixed.txt --no-reverse
```

## Using the GUI

### Step-by-Step

1. **Open the app** by running `python hebrew_fixer.py`

2. **Click "Open File..."** and select your document (TXT, DOCX, ODT, or RTF)

3. **The text is automatically processed** - you'll see the reversed Hebrew in the preview pane

4. **Check the "Reverse Hebrew words" checkbox** if you want to toggle the reversal on/off

5. **Click "Copy to Clipboard"** to copy the processed text

6. **Paste into Affinity Canvas**:
   - Select your text frame in Affinity Canvas
   - Paste with `Ctrl+V`

### GUI Features

- **Auto-processing**: Text is processed immediately when you open a file
- **Toggle reversal**: Uncheck the "Reverse Hebrew words" checkbox to see the original text
- **Copy button**: The green "Copy to Clipboard" button copies the processed text
- **RTL display**: The preview pane displays text right-to-left for easier reading

### Output Format Selection

The GUI automatically uses the same format as the input file:
- `.docx` input → `.docx` output (preserves formatting)
- `.odt` input → `.odt` output (preserves formatting)
- `.txt` input → `.txt` output
- `.rtf` input → `.txt` output (RTF markup is stripped)

## How It Works

### Nikud Stripping

The tool now strips all nikud (vowel marks) from Hebrew text before processing. Nikud are Unicode combining diacritical marks (category `Mn`) that render relative to their base character.

Affinity Canvas does not properly render combining characters for Hebrew text. When nikud are preserved:
- They appear as separate characters instead of combining with their base letter
- They may appear on the wrong side (left, right, or above instead of below)
- No Unicode control character or directional marker can fix this issue

**The `strip_nikud()` function removes all characters in the Unicode combining mark category (Mn):**

```python
def strip_nikud(text: str) -> str:
    """Remove nikud (vowel marks) from Hebrew text."""
    result = []
    for ch in text:
        if unicodedata.category(ch) != 'Mn':
            result.append(ch)
    return ''.join(result)
```

**Example:**
- Input: `שָׁלוֹם` (shin + qamats + shin-dot + lamed + vav + holam + mem)
- Output: `שלום` (just the base letters)

### DOCX Processing

For DOCX files, the tool:
1. Opens the document while preserving all formatting (bold, italic, fonts, sizes, alignment)
2. Sets `right_to_left = True` on all paragraphs
3. Adds `w:bidi w:val="1"` RTL direction markers to all runs
4. Processes the text (strips nikud, reverses words)
5. Saves the modified document

## Supported Formats

| Format | Input | Output | Notes |
|--------|-------|--------|-------|
| **TXT** | ✅ | ✅ | Plain text (UTF-8 encoding) |
| **DOCX** | ✅ | ✅ | Preserves all formatting |
| **ODT** | ✅ | ✅ | LibreOffice/OpenDocument format |
| **RTF** | ✅ | ✅ (as TXT) | RTF markup is stripped |

## Limitations

### ⚠️ Nikud (Vowel Marks) Cannot Be Preserved

**This is a fundamental limitation caused by Affinity Canvas, not the tool.**

Affinity Canvas does not properly support Unicode combining characters (category `Mn`). When Hebrew text with nikud is pasted into Affinity Canvas:

1. **Nikud appears as separate characters** - Instead of combining with their base letter, they render as independent glyphs
2. **Wrong position** - Nikud may appear to the left, right, or above the base letter instead of below it
3. **No Unicode fix exists** - There is no Unicode control character, directional marker, or combining sequence that can force proper rendering in an LTR context

**Technical details:**
- Hebrew nikud are Unicode combining diacritical marks in the range U+0591-U+05C7
- They rely on the text engine understanding RTL context to position them correctly
- Affinity Canvas treats pasted Hebrew text as LTR, breaking the combining behavior
- Precomposed Unicode forms (U+FB1D-U+FB4F) only exist for ligatures and dagesh marks, NOT for vowel points
- NFC/NFKC normalization cannot create precomposed forms for nikud because they don't exist in Unicode

**Workaround:**
- The tool strips nikud before processing automatically
- You can manually add nikud in Affinity Canvas after pasting if needed
- For documents that require nikud, consider using a different application that properly supports RTL text

### ⚠️ Affinity Canvas Character Rendering

- Characters may appear spaced out or rendered individually
- Complex Hebrew forms (final forms, ligatures) may not render correctly
- Font support may be limited for some Hebrew characters

### ⚠️ Platform-Specific Issues

- **Linux**: Requires X11 or Wayland display server for GUI mode
- **Windows**: May require setting execution policy for PowerShell scripts
- **macOS**: PyQt5 installation may require additional dependencies

## Troubleshooting

### "PyQt5 not installed" error

```bash
pip install PyQt5
```

### "python-docx not installed" error

```bash
pip install python-docx
```

### "odfpy not installed" error

```bash
pip install odfpy
```

### Virtual environment not activating

```bash
# Use 'source' or '.' to activate
source .venv/bin/activate

# Or use the full path
.venv/bin/python hebrew_fixer.py
```

### Text appears backwards after pasting

1. Check the "Reverse Hebrew words" checkbox is **checked** (enabled)
2. Try opening the file in the GUI and copying from there

### Desktop icon doesn't work

1. Make sure PyQt5 is installed in the virtual environment:
   ```bash
   cd /home/noah/HebrewRTLFixer/hebrew-text-fixer
   source .venv/bin/activate
   pip install PyQt5
   ```

2. Reinstall the desktop icon:
   ```bash
   cd desktop-launchers
   sudo bash install-desktop-icon.sh
   ```

3. Update the `.desktop` file with the correct path:
   ```bash
   nano ~/.local/share/applications/hebrew-text-fixer.desktop
   ```

### GUI doesn't start (no error message)

Check if there's a display server issue:
```bash
# For X11
export DISPLAY=:0
python hebrew_fixer.py

# For Wayland (may show warnings but should work)
python hebrew_fixer.py
```

### Wayland warning messages

```
qt.qpa.wayland: Wayland does not support QWindow::requestActivate()
```

These warnings are normal on Wayland and can be ignored. The GUI will still work.

## Technical Details

### File Structure

```
hebrew-text-fixer/
├── hebrew_fixer.py          # Main application (GUI + CLI)
├── requirements.txt         # Python dependencies
├── docs/
│   └── INSTRUCTIONS.md     # This file
├── desktop-launchers/
│   ├── run-gui.sh          # GUI launcher script
│   ├── install-desktop-icon.sh  # Desktop icon installer
│   ├── hebrew-text-fixer.desktop  # Desktop entry file
│   └── icon.svg            # Application icon
└── test-files/             # Test documents
    └── 08 Hebrew Treasures.docx
```

### CLI Arguments

| Argument | Description |
|----------|-------------|
| `--input, -i` | Path to input file (required for CLI mode) |
| `--output, -o` | Path to output file (default: same name with `_fixed` suffix) |
| `--format` | Output format: `txt`, `docx`, `odt` |
| `--no-reverse` | Don't reverse Hebrew text (output as-is) |
| `--gui` | Force GUI mode |

### Examples

```bash
# Fix Hebrew text and save with _fixed suffix
python hebrew_fixer.py --input input.docx

# Fix and save to specific path
python hebrew_fixer.py --input input.docx --output output.docx

# Fix without reversing (just process text)
python hebrew_fixer.py --input input.txt --output fixed.txt --no-reverse

# Fix ODT file
python hebrew_fixer.py --input input.odt --output fixed.odt --format odt
```

## License

This project is free to use for personal and commercial purposes.

## Credits

- Built with PyQt5, python-docx, odfpy, and regex libraries
- Hebrew Unicode range: U+0590 - U+05FF
- Nikud (vowel marks) Unicode range: U+0591 - U+05C7 (combining marks, category Mn)
