# Windows Installation Guide

## Quick Fix for lxml Compilation Error

The `lxml` package requires Microsoft Visual C++ build tools to compile from source on Windows. Here are several solutions:

## Option 1: Use Pre-compiled Wheels (Recommended)

Try installing a pre-compiled version:

```bash
pip install --only-binary=all lxml
```

## Option 2: Install Visual C++ Build Tools

1. Download and install [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. During installation, select "C++ build tools" workload
3. Restart your terminal and try again:
   ```bash
   pip install -r requirements.txt
   ```

## Option 3: Use Alternative Parser (No Compilation Required)

Install the alternative requirements that use `html5lib` instead of `lxml`:

```bash
pip install -r requirements_alternative.txt
```

## Option 4: Use the Helper Script

Run the automated installation script:

```bash
python install_dependencies.py
```

This script will:
- Install core dependencies
- Try to install lxml
- Fall back to html5lib if lxml fails
- Use built-in parser as last resort

## Option 5: Manual Installation with Fallbacks

Install packages one by one:

```bash
# Core packages (should work)
pip install requests==2.31.0
pip install beautifulsoup4==4.12.2
pip install fake-useragent==1.4.0
pip install python-dotenv==1.0.0

# Try lxml first
pip install lxml

# If lxml fails, use html5lib
pip install html5lib

# Optional: selenium
pip install selenium
```

## Why This Happens

- `lxml` is a C extension that needs to be compiled
- Windows doesn't include C++ compilers by default
- `html5lib` is pure Python and doesn't need compilation
- The built-in `html.parser` is always available but slower

## Performance Comparison

| Parser | Speed | Installation | Notes |
|--------|-------|--------------|-------|
| `lxml` | Fastest | Requires C++ tools | Best performance |
| `html5lib` | Medium | Easy | More robust parsing |
| `html.parser` | Slowest | Built-in | Always works |

## Testing Your Installation

After installation, test with:

```bash
python sms_scraper.py
```

The scraper will automatically detect which parser is available and use the best one.

## Troubleshooting

### Still getting errors?

1. **Check Python version**: Make sure you're using Python 3.7+
2. **Update pip**: `python -m pip install --upgrade pip`
3. **Use virtual environment**: `python -m venv venv && venv\Scripts\activate`
4. **Try conda**: `conda install lxml` (if using Anaconda)

### Need help?

- Check the logs in `sms_scraper.log`
- Run with debug mode: Set `log_level = 'DEBUG'` in `config.py`
- The scraper will work with any parser, just with different performance
