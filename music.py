import time
import sys
import os
import threading
import platform
import subprocess

# Try multiple methods to play music
pygame = None
pydub_available = False
vlc_available = False

try:
    import vlc
    # Test if VLC is actually available (requires VLC player installed)
    try:
        instance = vlc.Instance()
        vlc_available = True
    except:
        vlc_available = False
except (ImportError, OSError, FileNotFoundError):
    vlc_available = False

try:
    import pygame
    # Initialize pygame mixer with proper settings
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.mixer.init()
except ImportError:
    pygame = None

try:
    from pydub import AudioSegment
    from pydub.playback import play
    pydub_available = True
except ImportError:
    pydub_available = False

def play_music_vlc(filename):
    """Play music using VLC (most reliable for MP3)"""
    try:
        instance = vlc.Instance()
        player = instance.media_player_new()
        media = instance.media_new(os.path.abspath(filename))
        player.set_media(media)
        player.play()
        print(f"Playing {filename} with VLC...\n")
        time.sleep(0.5)
        return player
    except Exception as e:
        print(f"VLC error: {e}")
        return None

def play_music_pygame(filename):
    """Play music using pygame"""
    try:
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play(0)
        print(f"Playing {filename} with pygame...\n")
        time.sleep(0.5)
        return True
    except Exception as e:
        print(f"Pygame error: {e}")
        return False

def play_music_pydub(filename):
    """Play music using pydub (requires ffmpeg for MP3)"""
    try:
        audio = AudioSegment.from_mp3(filename)
        # Play in a separate thread so it doesn't block
        def play_audio():
            play(audio)
        
        thread = threading.Thread(target=play_audio, daemon=True)
        thread.start()
        print(f"Playing {filename} with pydub...\n")
        time.sleep(0.5)
        return True
    except Exception as e:
        print(f"Pydub error: {e}")
        return False

def play_music_windows(filename):
    """Play music using Windows default player"""
    try:
        if platform.system() == "Windows":
            # Try using PowerShell to play in background (minimized)
            abs_path = os.path.abspath(filename)
            try:
                # Use PowerShell to start minimized
                subprocess.Popen(
                    ['powershell', '-Command', f'Start-Process "{abs_path}" -WindowStyle Minimized'],
                    shell=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                print(f"Playing {filename}...\n")
                return True
            except:
                # Fallback to os.startfile
                os.startfile(abs_path)
                print(f"Playing {filename} with Windows media player...\n")
                return True
    except Exception as e:
        print(f"Windows player error: {e}")
    return False

def play_music(filename):
    """Play the MP3 file using the best available method"""
    if not os.path.exists(filename):
        print(f"Warning: {filename} not found in current directory")
        return None
    
    # Try VLC first (most reliable for MP3)
    if vlc_available:
        player = play_music_vlc(filename)
        if player:
            return player
    
    # Try pygame
    if pygame:
        if play_music_pygame(filename):
            return True
    
    # Try pydub
    if pydub_available:
        if play_music_pydub(filename):
            return True
    
    # Fallback to Windows default player
    if platform.system() == "Windows":
        if play_music_windows(filename):
            return True
    
    print("Could not play music - no working audio library found")
    return None

def print_lyrics():
    lyrics = [
        " Maybe it's 6:45",
        "Maybe I'm barely alive",
        "Maybe you've taken my shit for the last time, yeah",
        "Maybe I know that I'm drunk",
        "Maybe I know you're the one",
        "Maybe you thinking it's better if you drive",
        "…......Oh, 'cause girls like you run 'round with guys like me",
        "Til sun down when I come through",
        "I need a girl like you, yeah"
    ]
    delays = [0.7, 0.2, 0.5, 0.5, 0.5, 1.1, 0.5, 0.5, 0.3]
    print("Girls Like you: \n")
    time.sleep(1.2)
    for i, line in enumerate(lyrics):
        for char in line:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(0.06)
        print()
        time.sleep(delays[i])

if __name__ == "__main__":
    # Play the music file
    music_player = play_music("girls_like_you.mp3")
    
    # Print lyrics
    print_lyrics()
    
    # Keep the program running while music is playing
    if music_player:
        try:
            if vlc_available and hasattr(music_player, 'get_state'):
                # Wait for VLC to finish playing
                while music_player.get_state() not in [vlc.State.Ended, vlc.State.Stopped]:
                    time.sleep(0.1)
            elif pygame:
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            else:
                # For other methods, just wait a bit longer
                input("\nPress Enter to exit...")
        except KeyboardInterrupt:
            if vlc_available and isinstance(music_player, vlc.MediaPlayer):
                music_player.stop()
            elif pygame:
                pygame.mixer.music.stop()
            print("\n\nMusic stopped.")