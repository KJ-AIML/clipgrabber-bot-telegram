<div align="center">

# 🎬 CGB Bot

### Clip Grabber Bot for Telegram

<img src="assets/brand.png" alt="CGB Bot Logo" width="300">

*Download YouTube videos effortlessly with intelligent compression and seamless delivery*

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue.svg?logo=telegram)](https://core.telegram.org/bots)

[Features](#-features) • [Quick Start](#-quick-start) • [Usage](#-usage) • [Contributing](#-contributing)

</div>

---

## ✨ Features

- 🎥 **Full Resolution Downloads** - Get videos in the highest quality available
- 🔗 **Universal Format Support** - Works with all YouTube URL formats
  - Standard: `youtube.com/watch?v=...`
  - Short links: `youtu.be/...`
  - Shorts: `youtube.com/shorts/...`
- 🗜️ **Smart Compression** - Automatic optimization for Telegram's 50MB limit
- 📦 **Direct Downloads** - Fallback links for oversized content
- 🧹 **Auto Cleanup** - Intelligent file management with 24-hour retention
- 💬 **User-Friendly** - Clean interface with real-time progress updates

## 🚀 Quick Start

### Prerequisites

Ensure you have the following installed:

- [Python 3.13+](https://www.python.org/downloads/)
- [FFmpeg](https://ffmpeg.org/download.html)
- [uv](https://github.com/astral-sh/uv) (Python package manager)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd cgb-bot

# Install dependencies
uv sync

# Copy environment template
cp .env.example .env

# Edit .env and add your bot token
# TELEGRAM_TOKEN=your_bot_token_here
```

### Setting Up FFmpeg

<details>
<summary><b>macOS</b></summary>

```bash
brew install ffmpeg
```
</details>

<details>
<summary><b>Ubuntu/Debian</b></summary>

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```
</details>

<details>
<summary><b>Windows</b></summary>

Download from [FFmpeg official website](https://ffmpeg.org/download.html) and add to PATH
</details>

### Getting Your Bot Token

1. Open [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` and follow the setup wizard
3. Copy your bot token
4. Add it to `.env` file:
   ```env
   TELEGRAM_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

## 💻 Usage

### Starting the Bot

```bash
uv run src/main.py
```

### Available Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize the bot |
| `/help` | Display help information |

### Basic Workflow

1. Send any YouTube video link to the bot
2. Wait for the download progress indicator
3. Receive your video directly in the chat
4. For large files, get a direct download link

## 📁 Project Structure

```
cgb-bot/
├── src/
│   ├── bot.py           # Telegram bot implementation
│   ├── config.py        # Configuration management
│   ├── file_server.py   # HTTP server for large file downloads
│   ├── main.py          # Bot entry point
│   └── yt_dl.py         # YouTube video downloader
├── assets/              # Brand assets and logos
│   ├── brand.png
│   └── logo.png
├── downloads/           # Temporary video storage
├── .env.example         # Environment template
├── .gitignore           # Git ignore rules
├── .python-version      # Python version specification
├── pyproject.toml       # Project dependencies
├── uv.lock              # Dependency lock file
└── README.md           # Documentation
```

## 🎯 How It Works

### File Size Handling

CGB Bot implements a multi-tier approach to handle Telegram's 50MB file limit:

1. **Direct Upload** (< 50MB)
   - Instant delivery through Telegram

2. **Smart Compression** (50MB - 200MB)
   - Automatic quality optimization
   - Maintains visual fidelity

3. **Direct Download Links** (> 200MB or compression failure)
   - Temporary HTTP server
   - 24-hour access window

### Automatic Cleanup

- Files are stored in the `downloads` directory
- Automatic deletion after 24 hours
- Periodic cleanup tasks prevent storage overflow

## 🔧 Troubleshooting

<details>
<summary><b>Bot not responding</b></summary>

- Verify bot token in `.env` file
- Check bot process is running
- Confirm you're messaging the correct bot
- Review console logs for errors
</details>

<details>
<summary><b>Download failures</b></summary>

- Validate YouTube URL accessibility
- Check internet connection stability
- Note: Some videos may be region/age-restricted
- Verify yt-dlp is up to date
</details>

<details>
<summary><b>Compression issues</b></summary>

- Confirm FFmpeg installation: `ffmpeg -version`
- Ensure adequate disk space
- Check file format compatibility
- Review compression logs in console
</details>

<details>
<summary><b>Download links not working</b></summary>

- Verify bot is running (links require active server)
- Check if 24-hour expiration has passed
- Ensure port 8000 is not blocked by firewall
- Try regenerating the link
</details>

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. 🐛 **Report bugs** - Open an issue with detailed reproduction steps
2. 💡 **Suggest features** - Share your ideas in the issues section
3. 🔧 **Submit PRs** - Fork, create a feature branch, and submit a pull request
4. 📖 **Improve docs** - Help make the documentation better

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**[⬆ back to top](#-cgb-bot)**

Made with ❤️ for the Telegram community

</div>