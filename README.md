# 🎤 Voice-Controlled Music Player

A Python-based music player controlled entirely by **voice commands**. Control Spotify or local music playback using simple voice instructions without touching your keyboard or mouse.

## ✨ Features

- **🎤 Voice Commands**: Play, pause, skip, adjust volume with natural speech
- **🎵 Dual Playback**: Control Spotify OR play local music from your computer
- **🔊 Volume Control**: Adjust volume by voice percentage or up/down increments
- **🔐 Secure Credentials**: Spotify API keys stored safely in `.env` file
- **💬 Text-to-Speech Feedback**: Get audio feedback for each command (optional)
- **🪟 Windows System Volume**: Direct control of Windows audio levels (optional)
- **📱 Microphone Input**: Real-time speech recognition with timeout handling

## 🎯 Voice Commands

| Command | Action |
|---------|--------|
| `play` / `pause` | Toggle play/pause |
| `next` / `next track` | Skip to next track |
| `previous` / `prev` | Go to previous track |
| `volume up` | Increase volume by 10% |
| `volume down` | Decrease volume by 10% |
| `set volume to 50` | Set volume to specific percentage (0-100) |
| `quit` / `exit` | Exit application |

## 📋 Requirements

- **Python**: 3.12.0+
- **OS**: Windows (for pycaw audio control)
- **Microphone**: Connected and working
- **Internet**: Required for speech recognition and Spotify

## 🚀 Quick Start

### 1. Clone/Download Project
```bash
cd "c:\Indivisual Projects\Air swipe"
```

### 2. Create Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Spotify Credentials (Optional)
Create a `.env` file with:
```env
SPOTIPY_CLIENT_ID=your-client-id
SPOTIPY_CLIENT_SECRET=your-client-secret
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
```

### 5. Run the Application
```bash
python gesture_spotify_player.py
```

## 📦 Installation Details

### Prerequisites
- Windows 10/11
- Python 3.12.0+
- Spotify account (for Spotify control, optional)

### Virtual Environment Setup

**Create venv:**
```powershell
python -m venv venv
```

**Activate venv:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Install packages:**
```bash
pip install -r requirements.txt
```

**Check installation:**
```bash
python check_env.py
```

## 🔑 Spotify Setup (Optional)

### Get Spotify Credentials

1. Go to: https://developer.spotify.com/dashboard
2. Log in or create account
3. Create a new app
4. Get your **Client ID** and **Client Secret**
5. Add Redirect URI: `http://localhost:8888/callback`

### Configure .env File

Create `.env` in project root:
```env
SPOTIPY_CLIENT_ID=your-actual-client-id-here
SPOTIPY_CLIENT_SECRET=your-actual-client-secret-here
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
```

**Security Note**: `.env` file is in `.gitignore` - never commit credentials!

## 🎹 Local Music Setup

### Add Music Files

1. Create or verify `local_music/` folder exists
2. Add music files: `.mp3`, `.wav`, or `.ogg` format
3. Files auto-play in alphabetical order
4. Example: `local_music/Vows.mp3`

## 📂 Project Structure

```
Air swipe/
├── gesture_spotify_player.py   # Main application
├── spotify_auth.py             # Spotify authentication helper
├── check_env.py               # Environment verification tool
├── requirements.txt           # Python dependencies
├── .env                       # Spotify credentials (keep secret!)
├── .gitignore                 # Git exclusions
├── README.md                  # This file
├── CREDENTIALS_SETUP.md       # Detailed credential setup guide
├── local_music/               # Local music files
│   └── Vows.mp3
└── venv/                      # Virtual environment (auto-created)
```

## 🔧 Usage Examples

### Start Voice-Controlled Player
```powershell
cd "c:\Indivisual Projects\Air swipe"
.\venv\Scripts\Activate.ps1
python gesture_spotify_player.py
```

### Verify Environment
```bash
python check_env.py
```

**Output:**
```
✓ SPOTIPY_CLIENT_ID: Set
✓ SPOTIPY_CLIENT_SECRET: Set
✓ SPOTIPY_REDIRECT_URI: http://localhost:8888/callback
✓ ENVIRONMENT READY - All required packages installed!
```

### Debug Mode (No Audio)
```bash
python gesture_spotify_player.py --debug
```

### System Volume Control
```bash
python gesture_spotify_player.py --system-volume
```

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| SpeechRecognition | 3.16.1+ | Voice input recognition |
| pyttsx3 | 2.99+ | Text-to-speech feedback |
| pygame | 2.6.1+ | Local music playback |
| pycaw | 20251023+ | Windows audio control |
| pyaudio | 0.2.14+ | Microphone input |
| spotipy | 2.26.0+ | Spotify API integration |
| python-dotenv | 1.2.2+ | .env file handling |
| numpy | 2.4.6+ | Audio data processing |

## 🎤 How Voice Recognition Works

1. **Listening**: Microphone detects voice (2-second timeout)
2. **Recognition**: Google Speech API converts audio to text
3. **Parsing**: App matches text to voice commands
4. **Action**: Executes corresponding music control
5. **Feedback**: TTS responds with action confirmation

## 🔊 Supported Playback Methods

### Spotify (if credentials configured)
- ✅ Full playback control
- ✅ Device selection
- ✅ Automatic device detection
- ⚠️ Requires active Spotify account

### Local Playback (always available)
- ✅ MP3, WAV, OGG formats
- ✅ Autoplay on startup
- ✅ Volume control
- ✅ No internet required

**Fallback**: If Spotify unavailable, app automatically uses local playback

## 🐛 Troubleshooting

### Microphone Not Working
```bash
# Check microphone setup
python check_env.py

# Verify Windows audio devices
Get-AudioDevice
```

### "Could not understand audio"
- Speak clearly and slowly
- Reduce background noise
- Ensure microphone is selected as default device

### Spotify Connection Failed
```bash
# Verify credentials in .env
cat .env

# Check if credentials are set
echo $env:SPOTIPY_CLIENT_ID
```

### Import Errors
```bash
# Reinstall all packages
pip install -r requirements.txt --force-reinstall

# Verify installation
python check_env.py
```

### Virtual Environment Issues
```powershell
# Delete and recreate venv
rmdir venv -r -force
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 🔒 Security Best Practices

✅ **DO:**
- Store credentials in `.env` file only
- Keep `.env` in `.gitignore`
- Use strong, unique credentials
- Restrict Spotify app permissions to minimum needed
- Never share Client Secret

❌ **DON'T:**
- Commit `.env` to Git/GitHub
- Hardcode credentials in source code
- Share Client ID/Secret with others
- Use same credentials for multiple apps
- Store credentials in version control

## 🌐 System Requirements

- **OS**: Windows 10/11
- **Python**: 3.12.0 or higher
- **RAM**: 512 MB minimum
- **Disk**: 500 MB (including dependencies)
- **Internet**: Required for speech recognition and Spotify
- **Audio**: Working speakers/headphones + microphone

## 📝 Configuration Files

### `requirements.txt`
Lists all Python package dependencies. Install with:
```bash
pip install -r requirements.txt
```

### `.env`
Stores Spotify API credentials (kept secret):
```env
SPOTIPY_CLIENT_ID=24b724b2ae254feb874cc929bf9d4945
SPOTIPY_CLIENT_SECRET=6a9311f45f7d466081849bfaf2d45786
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
```

### `.gitignore`
Prevents committing sensitive files:
- `.env` - Credentials
- `venv/` - Virtual environment
- `__pycache__/` - Python cache
- `.cache` - Spotify cache

## 🚀 Advanced Usage

### Command Line Arguments
```bash
# Debug mode (print commands, no audio)
python gesture_spotify_player.py --debug

# Enable Windows system volume control
python gesture_spotify_player.py --system-volume

# Both options
python gesture_spotify_player.py --debug --system-volume
```

### Custom Music Folder
Edit `gesture_spotify_player.py` in the `main()` function:
```python
# Default: 'local_music'
lc = LocalController(music_folder='path/to/your/music')
```

## 📖 Additional Resources

- **Spotify Developer**: https://developer.spotify.com
- **SpeechRecognition Docs**: https://github.com/Uberi/speech_recognition
- **pyttsx3 Docs**: https://pyttsx3.readthedocs.io
- **Pygame Docs**: https://www.pygame.org/docs
- **pycaw Docs**: https://github.com/AndreMiras/pycaw

## 📝 License

Free to use and modify for personal projects.

## 🤝 Contributing

Found a bug or have an idea? Feel free to improve the code!

## 📧 Support

For issues or questions:
1. Check `CREDENTIALS_SETUP.md` for detailed setup guide
2. Run `python check_env.py` to diagnose problems
3. Review troubleshooting section above

## 🎉 Quick Test

Test voice recognition without running the full app:
```python
import speech_recognition as sr

recognizer = sr.Recognizer()
with sr.Microphone() as source:
    print("Say something!")
    audio = recognizer.listen(source)
    text = recognizer.recognize_google(audio)
    print(f"You said: {text}")
```

---

**Version**: 1.0.0  
**Last Updated**: June 13, 2026  
**Status**: ✅ Ready for use
