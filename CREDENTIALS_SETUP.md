# Credentials Setup Guide

## 🎵 Spotify Integration (Optional)

If you want to control Spotify playback with voice commands, you need Spotify API credentials.

### Step 1: Create Spotify Developer App

1. Go to: https://developer.spotify.com/dashboard
2. Log in (create account if needed)
3. Click "Create an App"
4. Accept terms and create
5. You'll get:
   - **Client ID**
   - **Client Secret**

### Step 2: Set Redirect URI

1. In your app settings, add Redirect URI: `http://localhost:8888/callback`

### Step 3: Set Environment Variables (Windows)

Open **PowerShell as Administrator** and run:

```powershell
setx SPOTIPY_CLIENT_ID "your-actual-client-id"
setx SPOTIPY_CLIENT_SECRET "your-actual-client-secret"
setx SPOTIPY_REDIRECT_URI "http://localhost:8888/callback"
```

**⚠️ Important**: 
- Replace `your-actual-client-id` and `your-actual-client-secret` with your real credentials
- After running `setx`, **restart your terminal/VS Code** for variables to take effect
- Never commit credentials to Git!

### Step 4: Verify

Run this to confirm variables are set:

```powershell
echo $env:SPOTIPY_CLIENT_ID
echo $env:SPOTIPY_CLIENT_SECRET
echo $env:SPOTIPY_REDIRECT_URI
```

## 🎤 Voice Recognition (No Key Needed!)

The `SpeechRecognition` library uses Google's free speech API - no API key required!

## 🎧 Local Music Playback (No Key Needed!)

Just add MP3/WAV/OGG files to `local_music/` folder.

## 📝 Without Spotify

If you don't set Spotify credentials, the app will:
- ✅ Still work with voice commands
- ✅ Play local music from `local_music/` folder
- ❌ Cannot control Spotify
- The app will print a helpful message

## 🔒 Security Best Practices

✅ **DO:**
- Use environment variables for secrets
- Keep credentials out of code
- Restrict app permissions to minimum needed

❌ **DON'T:**
- Hardcode credentials in source files
- Share Client Secret publicly
- Commit `.env` files to Git

## Supported Scopes

The app requests these Spotify permissions:
- `user-modify-playback-state` - Play/pause, next, previous
- `user-read-playback-state` - Read current playback
- `user-read-currently-playing` - Get current track info
