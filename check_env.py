"""Environment checker for the voice-controlled music player.

Run this to verify all required packages are installed and working.
"""
import importlib
import os
import sys

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

print('=' * 60)
print('VOICE-CONTROLLED MUSIC PLAYER - ENVIRONMENT CHECK')
print('=' * 60)

# Check Python version
print(f'\n🐍 Python Version: {sys.version}')
print(f'📍 Location: {os.path.abspath(__file__)}')

# Check required packages
required_mods = {
    'speech_recognition': 'SpeechRecognition',
    'pyttsx3': 'Text-to-Speech',
    'pygame': 'Local Music Playback',
    'pycaw': 'Windows Audio Control',
    'pyaudio': 'Microphone Input',
}

print('\n✓ REQUIRED PACKAGES:')
all_ok = True
for mod, description in required_mods.items():
    try:
        importlib.import_module(mod)
        print(f'  ✓ {mod:20} ({description})')
    except Exception as e:
        print(f'  ✗ {mod:20} ERROR: {e}')
        all_ok = False

# Check optional packages
optional_mods = {
    'spotipy': 'Spotify Integration',
}

print('\n⚠ OPTIONAL PACKAGES:')
for mod, description in optional_mods.items():
    try:
        importlib.import_module(mod)
        print(f'  ✓ {mod:20} ({description})')
    except Exception as e:
        print(f'  ✗ {mod:20} ({description}) - Not installed')

# Check Spotify credentials
print('\n🎵 SPOTIFY CREDENTIALS:')
cid = os.environ.get('SPOTIPY_CLIENT_ID')
csr = os.environ.get('SPOTIPY_CLIENT_SECRET')
ruri = os.environ.get('SPOTIPY_REDIRECT_URI')

if cid and csr:
    print(f'  ✓ SPOTIPY_CLIENT_ID: Set')
    print(f'  ✓ SPOTIPY_CLIENT_SECRET: Set')
    print(f'  ✓ SPOTIPY_REDIRECT_URI: {ruri or "Not set (using default)"}')
else:
    print(f'  ⚠ Spotify credentials not configured')
    print(f'    Run: setx SPOTIPY_CLIENT_ID "your-client-id"')
    print(f'    Run: setx SPOTIPY_CLIENT_SECRET "your-client-secret"')
    print(f'    Then restart terminal/IDE')

print('\n' + '=' * 60)
if all_ok:
    print('✓ ENVIRONMENT READY - All required packages installed!')
else:
    print('✗ ENVIRONMENT INCOMPLETE - Install missing packages with:')
    print('  pip install -r requirements.txt')
print('=' * 60)