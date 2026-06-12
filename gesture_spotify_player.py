"""
Voice-controlled music player using Speech Recognition + Spotipy (optional).

Voice Commands:
- "play" / "pause" -> toggle play/pause
- "next" / "next track" -> next track
- "previous" / "prev" -> previous track
- "volume up" / "volume down" -> adjust volume
- "set volume to X" -> set volume to X percent
- "quit" / "exit" -> exit the app

Requirements: speech_recognition, pyttsx3, pygame (for local playback).
Optional: spotipy (Spotify API), pycaw (Windows system volume).

Configuration: Create a .env file with Spotify credentials:
  SPOTIPY_CLIENT_ID=your-client-id
  SPOTIPY_CLIENT_SECRET=your-client-secret
  SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
"""

import os
import time
import argparse
import re

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Using system environment variables.")

# Speech Recognition (required)
try:
    import speech_recognition as sr
except Exception:
    raise RuntimeError("speech_recognition is required: pip install speech_recognition")

# Text-to-speech feedback (optional)
try:
    import pyttsx3
    _has_tts = True
except Exception:
    _has_tts = False

# pygame is optional for local playback
try:
    import pygame
except Exception:
    pygame = None

# spotipy is optional; import it separately
try:
    import spotipy
    from spotipy.oauth2 import SpotifyOAuth
except Exception:
    spotipy = None
    SpotifyOAuth = None

# pycaw (Windows-only) optional for system volume control
try:
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    _has_pycaw = True
except Exception:
    _has_pycaw = False


### --- Utilities ----------------------------------------------------------------

def now():
    return time.time()

def speak(text):
    """Text-to-speech feedback if pyttsx3 is available."""
    if not _has_tts:
        return
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS error: {e}")


### --- Voice Command Detector ---------------------------------------------------

class VoiceCommandDetector:
    """Detects voice commands from microphone input using speech recognition."""
    def __init__(self, language='en-US', timeout=2):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.language = language
        self.timeout = timeout
        self.commands = {
            'play': 'toggle',
            'pause': 'toggle',
            'next': 'next',
            'next track': 'next',
            'previous': 'prev',
            'prev': 'prev',
            'volume up': 'volume_up',
            'volume down': 'volume_down',
            'quit': 'quit',
            'exit': 'quit',
        }
        print("Voice command detector ready. Say a command to control playback.")
        
    def listen_for_command(self):
        """Listen to microphone and return recognized command."""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=self.timeout, phrase_time_limit=3)
            
            text = self.recognizer.recognize_google(audio, language=self.language).lower()
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            print(f"Listen error: {e}")
            return None
    
    def parse_command(self, text):
        """Parse recognized text and return command type and data."""
        if not text:
            return None, None
        
        # Check for direct command matches
        for cmd_phrase, cmd_type in self.commands.items():
            if cmd_phrase in text:
                return cmd_type, None
        
        # Check for volume number (e.g., "set volume to 50")
        if 'volume' in text and 'set' in text:
            match = re.search(r'(\d+)', text)
            if match:
                vol = int(match.group(1))
                return 'set_volume', vol
        
        # Check for volume adjustment
        if 'volume' in text:
            if 'up' in text or 'increase' in text:
                return 'volume_up', None
            elif 'down' in text or 'decrease' in text:
                return 'volume_down', None
        
        return None, None



### --- Spotify Controller ------------------------------------------------------

class SpotifyController:
    """
    Spotify controller that:
    - reads credentials from .env file or environment variables
    - performs OAuth (opens browser)
    - selects a default device (prefer active)
    - exposes playback control methods using device_id when possible
    """
    def __init__(self, scope='user-modify-playback-state user-read-playback-state user-read-currently-playing'):
        if spotipy is None or SpotifyOAuth is None:
            raise RuntimeError('spotipy is not installed or available in this environment')

        # Read credentials from .env or environment variables
        cid = os.environ.get('SPOTIPY_CLIENT_ID')
        csr = os.environ.get('SPOTIPY_CLIENT_SECRET')
        ruri = os.environ.get('SPOTIPY_REDIRECT_URI', 'http://127.0.0.1:8888/callback')
        
        if not cid or not csr:
            raise RuntimeError(
                'Spotify credentials not found!\n\n'
                'Create a .env file in the project root with:\n'
                '  SPOTIPY_CLIENT_ID=your-client-id\n'
                '  SPOTIPY_CLIENT_SECRET=your-client-secret\n'
                '  SPOTIPY_REDIRECT_URI=http://localhost:8888/callback\n\n'
                'Or set environment variables:\n'
                '  setx SPOTIPY_CLIENT_ID "your-client-id"\n'
                '  setx SPOTIPY_CLIENT_SECRET "your-client-secret"\n'
                '  setx SPOTIPY_REDIRECT_URI "http://localhost:8888/callback"\n\n'
                'Get credentials from: https://developer.spotify.com/dashboard'
            )

        # Store in environment for SpotifyOAuth to use
        os.environ['SPOTIPY_CLIENT_ID'] = cid
        os.environ['SPOTIPY_CLIENT_SECRET'] = csr
        os.environ['SPOTIPY_REDIRECT_URI'] = ruri

        # Create auth manager and Spotify client. open_browser True tries to capture redirect automatically.
        self.auth_manager = SpotifyOAuth(scope=scope, open_browser=True)
        self.sp = spotipy.Spotify(auth_manager=self.auth_manager)

        # Select default device
        self.default_device = None
        try:
            devs = self.sp.devices().get('devices', [])
            active = [d for d in devs if d.get('is_active')]
            if active:
                self.default_device = active[0]['id']
            elif devs:
                self.default_device = devs[0]['id']
            else:
                self.default_device = None
            print("Spotify devices:", [d.get('name') for d in devs])
            print("Default device id:", self.default_device)
        except Exception as e:
            print("Could not query devices:", e)
            self.default_device = None

    def is_available(self):
        try:
            devs = self.sp.devices()
            return bool(devs and devs.get('devices'))
        except Exception:
            return False

    def toggle_play_pause(self):
        try:
            cur = self.sp.current_playback()
            # if playing -> pause
            if cur and cur.get('is_playing'):
                self.sp.pause_playback(device_id=self.default_device)
            else:
                # if resume is disallowed, call start_playback; otherwise start_playback works as resume too
                if cur and cur.get('actions', {}).get('disallows', {}).get('resuming', False):
                    self.sp.start_playback(device_id=self.default_device)
                else:
                    self.sp.start_playback(device_id=self.default_device)
            return True
        except Exception as e:
            print('Spotify play/pause error:', e)
            return False

    def next(self):
        try:
            self.sp.next_track(device_id=self.default_device)
            return True
        except Exception as e:
            print('Spotify next error:', e)
            return False

    def previous(self):
        try:
            self.sp.previous_track(device_id=self.default_device)
            return True
        except Exception as e:
            print('Spotify prev error:', e)
            return False

    def set_volume(self, vol_percent):
        try:
            vol = max(0, min(100, int(vol_percent)))
            if self.default_device:
                self.sp.volume(vol, device_id=self.default_device)
            else:
                self.sp.volume(vol)
            return True
        except Exception as e:
            print('Spotify set volume error:', e)
            return False

    def currently_playing(self):
        try:
            cur = self.sp.current_playback()
            if cur and cur.get('item'):
                return f"{cur['item']['name']} - {', '.join([a['name'] for a in cur['item']['artists']])}"
            return None
        except Exception:
            return None


### --- Local Controller ---------------------------------------------------------

class LocalController:
    def __init__(self, music_folder='local_music', autoplay=True):
        if pygame is None:
            raise RuntimeError('pygame is required for local playback')
        # pre-init to improve compatibility for some codecs/devices
        try:
            pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=4096)
            pygame.mixer.init()
        except Exception as e:
            raise RuntimeError(f'pygame.mixer.init() failed: {e}')
        print("pygame.mixer initialized:", pygame.mixer.get_init())

        self.music_folder = music_folder
        self.track_paths = []
        # support either a folder or a direct file path
        if os.path.isdir(music_folder):
            for f in sorted(os.listdir(music_folder)):
                if f.lower().endswith(('.mp3', '.wav', '.ogg')):
                    self.track_paths.append(os.path.join(music_folder, f))
        elif os.path.isfile(music_folder) and music_folder.lower().endswith(('.mp3', '.wav', '.ogg')):
            self.track_paths.append(music_folder)

        print("LocalController found tracks:", [os.path.basename(p) for p in self.track_paths])

        self.idx = 0
        self.paused = True
        self.volume = 0.5
        pygame.mixer.music.set_volume(self.volume)
        if self.track_paths:
            try:
                pygame.mixer.music.load(self.track_paths[self.idx])
                if autoplay:
                    pygame.mixer.music.play()
                    self.paused = False
                    print("Auto-playing:", self.track_paths[self.idx])
            except Exception as e:
                print("Failed to load/play track:", e)

    def is_available(self):
        return len(self.track_paths) > 0

    def toggle_play_pause(self):
        if not self.track_paths:
            return False
        if pygame.mixer.music.get_busy() and not self.paused:
            pygame.mixer.music.pause()
            self.paused = True
        else:
            if self.paused:
                pygame.mixer.music.unpause()
                self.paused = False
            else:
                pygame.mixer.music.play()
                self.paused = False
        return True

    def next(self):
        if not self.track_paths:
            return False
        self.idx = (self.idx + 1) % len(self.track_paths)
        pygame.mixer.music.load(self.track_paths[self.idx])
        pygame.mixer.music.play()
        self.paused = False
        return True

    def previous(self):
        if not self.track_paths:
            return False
        self.idx = (self.idx - 1) % len(self.track_paths)
        pygame.mixer.music.load(self.track_paths[self.idx])
        pygame.mixer.music.play()
        self.paused = False
        return True

    def set_volume(self, vol_percent):
        v = max(0, min(100, vol_percent)) / 100.0
        self.volume = v
        pygame.mixer.music.set_volume(self.volume)
        return True

    def currently_playing(self):
        if not self.track_paths:
            return None
        return os.path.basename(self.track_paths[self.idx])


### --- Feedback helpers ---------------------------------------------------------

def print_status(controller, current_volume):
    """Print current status to console."""
    if not controller:
        print("No controller available")
        return
    
    try:
        track = controller.currently_playing()
        status = "Playing" if hasattr(controller, 'paused') and not controller.paused else "Paused"
        print(f"[{status}] {track or '(no track)'} | Volume: {current_volume}%")
    except Exception:
        print("Status unavailable")


### --- System volume helper (pycaw) --------------------------------------------

def set_system_volume(vol_percent):
    """Set Windows master volume (0-100) using pycaw if available. Returns True/False."""
    if not _has_pycaw:
        print('pycaw not available: cannot set system volume')
        return False
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        try:
            volume.SetMasterVolumeLevelScalar(max(0.0, min(1.0, vol_percent / 100.0)), None)
        except Exception:
            vol_scalar = max(0.0, min(1.0, vol_percent / 100.0))
            dB = -65.25 + vol_scalar * 65.25
            volume.SetMasterVolumeLevel(dB, None)
        return True
    except Exception as e:
        print('pycaw set volume exception:', e)
        return False


### --- Main app -----------------------------------------------------------------

def main(debug=False, args=None):
    print('Starting voice-controlled player (debug=' + str(debug) + ')')
    
    use_system_volume = False
    if args is not None and getattr(args, 'system_volume', False):
        if _has_pycaw:
            use_system_volume = True
            print('System volume control enabled (pycaw detected).')
        else:
            print('Requested --system-volume but pycaw not installed. Using internal volume.')

    controller = None
    using = None
    if debug:
        print('Debug mode: commands will be printed but no audio will play.')
    else:
        # try Spotify first
        if spotipy is not None:
            try:
                spc = SpotifyController()
                # if Spotify has at least one device, use it
                if spc.is_available():
                    controller = spc
                    using = 'spotify'
                    print('Initialized Spotify controller and using Spotify for playback.')
                else:
                    print('Spotify authenticated but no devices found. Will try local playback.')
                    controller = None
            except Exception as e:
                print('Spotify init error (will try local):', e)
                controller = None

        if controller is None:
            try:
                lc = LocalController()
                controller = lc
                using = 'local'
                if lc.is_available():
                    print('Using local playback from', lc.music_folder)
                else:
                    print('Local controller initialized but no tracks found in local_music/.')
            except Exception as e:
                print('Local controller error or pygame missing:', e)
                controller = None

    # Initialize voice detector
    detector = VoiceCommandDetector()
    current_volume = 50
    
    try:
        while True:
            # Listen for voice command
            text = detector.listen_for_command()
            if not text:
                continue
            
            command, data = detector.parse_command(text)
            
            if command is None:
                print("Command not recognized. Try: play, pause, next, previous, volume up/down, quit")
                continue
            
            print(f'[COMMAND] {command}' + (f' -> {data}' if data else ''))
            
            # Handle commands
            if command == 'toggle':
                if controller:
                    ok = controller.toggle_play_pause()
                    speak("Play pause toggled" if ok else "Toggle failed")
                    print("✓ PLAY/PAUSE" if ok else "✗ PLAY/PAUSE FAILED")
                    
            elif command == 'next':
                if controller:
                    ok = controller.next()
                    speak("Next track" if ok else "Next failed")
                    print("✓ NEXT" if ok else "✗ NEXT FAILED")
                    
            elif command == 'prev':
                if controller:
                    ok = controller.previous()
                    speak("Previous track" if ok else "Previous failed")
                    print("✓ PREVIOUS" if ok else "✗ PREVIOUS FAILED")
                    
            elif command == 'volume_up':
                current_volume = min(100, current_volume + 10)
                if use_system_volume:
                    set_system_volume(current_volume)
                else:
                    if controller:
                        try:
                            controller.set_volume(current_volume)
                        except Exception:
                            pass
                speak(f"Volume {current_volume} percent")
                print(f"✓ VOLUME UP -> {current_volume}%")
                
            elif command == 'volume_down':
                current_volume = max(0, current_volume - 10)
                if use_system_volume:
                    set_system_volume(current_volume)
                else:
                    if controller:
                        try:
                            controller.set_volume(current_volume)
                        except Exception:
                            pass
                speak(f"Volume {current_volume} percent")
                print(f"✓ VOLUME DOWN -> {current_volume}%")
                
            elif command == 'set_volume':
                current_volume = data
                if use_system_volume:
                    set_system_volume(current_volume)
                else:
                    if controller:
                        try:
                            controller.set_volume(current_volume)
                        except Exception:
                            pass
                speak(f"Volume set to {current_volume} percent")
                print(f"✓ VOLUME SET -> {current_volume}%")
                
            elif command == 'quit':
                speak("Goodbye")
                print("✓ QUIT")
                break
            
            # Print status
            print_status(controller, current_volume)
            print()
            
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        print("Shutting down voice-controlled player")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Voice-controlled music player')
    parser.add_argument('--debug', action='store_true', help='Run in debug mode (no audio playback, prints commands)')
    parser.add_argument('--system-volume', action='store_true', dest='system_volume', help='Enable Windows master volume control via pycaw')
    args = parser.parse_args()
    main(debug=args.debug, args=args)
