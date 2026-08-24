# PeckProof - Chinese Text Proofreading Tool

A desktop text proofreading tool based on PySide6, supporting both offline and AI modes for checking typos, easily confused words, and grammatical errors in Chinese texts.

---

**[中文版](README.md)** | **English Version**

## Features

### Offline Mode
- Built-in basic dictionary (typos, easily confused words, grammar rules)
- No internet connection required
- Low computational requirements
- Real-time highlighting of problem locations

### AI Mode
- Integration with third-party AI services (DeepSeek, mimo, OpenAI, Claude, etc.)
- One-time identification of multiple types of problems in large Chinese texts
- High accuracy with low false positive rate
- Multi-block concurrent processing, significantly improving long text checking speed
- Real-time progress dialog during AI checking with cancellation support
- Support for saving multiple API preset configurations for quick switching between different service providers

### Core Features
- **Typo Check**: Identify common typos (e.g., "按装" → "安装")
- **Confused Words Check**: Identify easily confused words (e.g., incorrect usage of "的/地/得")
- **Grammar Check**: Identify grammatical errors, improper collocations, etc.
- **User Dictionary**: Support for custom ignored words and error mappings
- **Report Export**: Generate TXT format proofreading reports

## Installation

### 1. Install Python
Ensure Python 3.10 or higher is installed.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Program
```bash
python main.py
```

## Usage Instructions

### Basic Operations
1. **Import Text**: Click the "Import TXT" button or directly paste text
2. **Select Mode**: Choose "Offline Mode" or "AI Mode" in the toolbar
3. **Start Checking**: Click the "Start Checking" button
4. **View Results**: View highlighted problems and problem list on the right side
5. **Export Report**: Click the "Export Report" button to save TXT format report

### Offline Mode
- No additional configuration required, ready to use out of the box
- Limited checking capability, may have missed or false reports
- Suitable for quick checking and basic proofreading

### AI Mode
1. Click the "Settings" button to open the settings dialog
2. Configure in the "API Settings" tab:
   - Base URL: API service provider address (e.g., `https://api.deepseek.com`)
   - API Key: Your API key
   - Model: Select or enter model name
3. Click "Test Connection" to verify configuration
4. Switch to "AI Mode" to start using

**Supported Models:**

| Provider | Model | Features |
|----------|-------|----------|
| DeepSeek | deepseek-v4-flash | Fast speed, low price, recommended for daily use |
| DeepSeek | deepseek-v4-pro | Strongest capability, suitable for complex texts |
| mimo | mimo-v2.5-pro | Strong reasoning ability |
| OpenAI | gpt-4o | Strong multimodal capability |
| OpenAI | gpt-4o-mini | Lightweight and fast |
| Anthropic | claude-3-5-sonnet | Strong long text processing capability |

**Performance Optimization:**
- Block size: 5000 characters (reduce number of blocks)
- Concurrent processing: Up to 5 blocks processed simultaneously
- Default timeout: 120 seconds (can be adjusted to 300 seconds in settings)

### API Preset Management
The preset function allows you to save multiple API configurations for quick switching between different service providers:

**Creating Presets:**
1. Configure API parameters in the "API Settings" tab
2. Click the "New" button and enter preset name (e.g., "DeepSeek", "GPT-4", etc.)
3. Presets will save all current API configurations

**Switching Presets:**
- **Method 1**: In the settings dialog "API Settings" tab, use the preset dropdown at the top to switch
- **Method 2**: Quickly switch in the main window toolbar preset dropdown (only shows preset names)

**Managing Presets:**
- **Rename**: Select preset and click "Rename" button
- **Delete**: Select preset and click "Delete" button (must keep at least one preset)
- **Edit**: Select preset, modify API configuration below, click "Save" to update the preset

### Dictionary Management
In the "Dictionary Management" tab of the settings dialog:
- **Ignore List/Whitelist**: Add words you don't want to be marked
- **Error → Correct Mapping**: Customize correct spellings for error words

### Prompt Customization
In the "Prompts" tab of the settings dialog:
- You can customize system prompts and user prompts
- Affects the checking effect of AI mode

## Project Structure

```
PeckProof/
├── main.py                 # Main entry file
├── requirements.txt        # Dependency list
├── README.md              # Project documentation (Chinese)
├── README_EN.md           # Project documentation (English)
├── create_dictionaries.py # Dictionary creation script
├── test_app.py            # Application test script
├── peckproof/             # Main code directory
│   ├── __init__.py
│   ├── ui/                # User interface module
│   │   ├── __init__.py
│   │   ├── main_window.py     # Main window
│   │   ├── settings_dialog.py # Settings dialog
│   │   └── progress_dialog.py # Progress dialog
│   ├── core/              # Core business logic
│   │   ├── __init__.py
│   │   ├── config.py          # Configuration management
│   │   ├── dictionary.py      # Dictionary loading
│   │   ├── offline_checker.py # Offline checker
│   │   ├── ai_checker.py      # AI checker
│   │   ├── checker.py         # Proofreading engine scheduler
│   │   └── app_controller.py  # Application controller
│   └── utils/             # Utility functions
│       ├── __init__.py
│       ├── encryption.py      # Encryption utility
│       └── report.py          # Report generation
├── dict/                  # Dictionary files directory
│   ├── wrong_chars.json       # Typo dictionary
│   ├── confused_words.json    # Easily confused words dictionary
│   └── grammar_rules.json     # Grammar rules dictionary
├── config/                # Configuration files directory
└── resources/             # Resources directory
```

## Configuration Files

Program configuration is stored in the following locations:
- **Windows**: `%APPDATA%/PeckProof/config.json`
- **macOS**: `~/Library/Application Support/PeckProof/config.json`
- **Linux**: `~/.config/PeckProof/config.json`

User dictionary is stored in the `user_dict.json` file in the same directory.

## Packaging as Executable

### Using PyInstaller
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name PeckProof main.py
```

### Using Nuitka
```bash
pip install nuitka
nuitka --standalone --onefile --enable-plugin=pyside6 --windows-console-mode=disable main.py
```

## Development Guide

### Adding New Typo Mappings
1. Edit the `dict/wrong_chars.json` file
2. Add in the format: `{"error": "error_word", "correct": "correct_word"}`
3. Restart the program

### Adding New Easily Confused Words
1. Edit the `dict/confused_words.json` file
2. Add in the format: `{"error": "confused_word", "correct": "correct_word", "context": "usage_context"}`
3. Restart the program

### Adding New Grammar Rules
1. Edit the `dict/grammar_rules.json` file
2. Add in the format: `{"pattern": "regular_expression", "description": "problem_description"}`
3. Restart the program

## FAQ

### Q: Offline mode checking is not accurate, what should I do?
A: Offline mode is based on basic dictionaries with limited checking capability. Suggestions:
1. Use the "Dictionary Management" function to add custom mappings
2. Switch to AI mode for more accurate checking

### Q: AI mode connection fails, what should I do?
A: Please check:
1. Whether the API Key is correct
2. Whether the Base URL is accessible
3. Whether the network connection is normal
4. Click the "Test Connection" button to verify configuration

### Q: AI checking times out, what should I do?
A: You can try:
1. Increase timeout time in settings (maximum 300 seconds)
2. Switch to a faster model (e.g., deepseek-v4-flash)
3. Check network connection, use proxy if necessary

### Q: AI checking is slow, what should I do?
A: You can try:
1. Use the deepseek-v4-flash model (fast speed, low price)
2. Reduce max_tokens setting (e.g., 4096)
3. Check text length, ultra-long texts will be automatically split into blocks for concurrent processing

### Q: Can the progress dialog be cancelled?
A: Yes. Click the "Cancel" button on the progress dialog to stop the current checking.

### Q: How to update the dictionary?
A: You can update through the following methods:
1. Manually edit JSON files in the `dict/` directory
2. Use the "Dictionary Management" function to add custom mappings
3. Wait for subsequent versions to update built-in dictionaries

## Changelog

### v1.0.0
- Initial version release
- Implemented offline mode checking
- Implemented AI mode checking
- Implemented user dictionary management
- Implemented report export function
- Implemented prompt customization function

### v1.0.1
- Fixed regex catastrophic backtracking causing crash issues
- Optimized offline checker performance
- Added boundary condition tests
- Optimized UI interface
- Added prompt customization function
- Added API connection check function
- Added regex timeout protection mechanism (100ms timeout limit)

### v1.1.0
- Added API preset management function, supporting saving multiple API configurations
- Support for quick switching between multiple presets
- Added preset quick switch dropdown in toolbar
- Added preset management interface in settings dialog (create, rename, delete)
- Optimized configuration file structure, supporting preset data storage

### v1.2.0
- AI checking concurrent processing, up to 5 blocks processed simultaneously
- Real-time progress display during AI checking with cancellation support
- Support for DeepSeek V4 series (deepseek-v4-flash, deepseek-v4-pro)
- Streamlined prompts, reducing token consumption and improving response speed
- Default timeout 120 seconds, adjustable to maximum 300 seconds
- Enhanced JSON parsing, supporting Markdown code blocks, mixed text, and other formats
- Fixed data cross-talk issue during preset switching

## Project Status

### Completed Features
- ✅ Offline mode checking (based on built-in dictionaries)
- ✅ AI mode checking (supporting DeepSeek, mimo, OpenAI, Claude, etc.)
- ✅ User dictionary management (ignore list and error mappings)
- ✅ Report export function (TXT format)
- ✅ Prompt customization function
- ✅ Application packaging (PyInstaller and Nuitka)
- ✅ Offline checker performance optimization (regex timeout protection)
- ✅ API preset management (support for quick switching between multiple API configurations)
- ✅ AI checking concurrent processing (multiple blocks processed simultaneously)
- ✅ Progress dialog (real-time progress display with cancellation support)
- ✅ Response format compatibility (support for multiple JSON formats)

### Fix History
#### 2026-08-24: Fixed regex catastrophic backtracking causing crash issues
**Problem Description**: The application would suddenly crash when processing certain specific texts in offline checking mode, without any error messages.

**Root Cause**: Multiple regular expressions in `offline_checker.py` had catastrophic backtracking issues:
1. Approximate expressions `大约|约` followed by numbers + quantifiers caused exponential backtracking
2. Negative expressions `防止|避免|禁止` followed by multiple negative words caused combinatorial explosion
3. Missing subject expressions with nested quantifiers caused backtracking

**Solution**:
1. Added placeholder boundary constraints for all complex regular expressions (e.g., `(?<!\d)`)
2. Added regex timeout protection mechanism (100ms timeout limit)
3. Optimized regex structure to reduce backtracking possibilities

**Fixed Files**:
- `peckproof/core/offline_checker.py`: Optimized regex and added timeout protection
- `test_offline_checker.py`: Added boundary condition tests

**Verification Results**: The application no longer crashes due to specific text content, and offline checking functions normally.

## License

This project is licensed under the MIT License.