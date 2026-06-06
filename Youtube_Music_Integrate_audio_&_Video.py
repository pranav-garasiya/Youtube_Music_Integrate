import sys
import os
import tkinter as tk
from tkinter import messagebox

# 1. Tamari yt-dlp library no exact path
sys.path.append(r"C:\Users\acer\AppData\Local\Programs\Python\Python310\Lib\site-packages")

# 2. DaVinci Resolve na console error mate no Fix
if not hasattr(sys.stdout, 'flush'):
    sys.stdout.flush = lambda: None
if not hasattr(sys.stderr, 'flush'):
    sys.stderr.flush = lambda: None

import yt_dlp

# DaVinci Resolve & Fusion API connection setup
try:
    resolve = bmd.scriptapp("Resolve")
    fusion = resolve.Fusion()
    ui = fusion.UIManager
    dispatcher = bmd.UIDispatcher(ui)
    
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
except NameError:
    print("Error: Aa script fkt DaVinci Resolve ni andar thi j run thase.")
    sys.exit()

# Notification Popup Function
def show_popup(title, message):
    root = tk.Tk()
    root.withdraw() # Hide the main empty tk window
    root.attributes("-topmost", True) # Pop up aagad (front) aavse
    if "Error" in title:
        messagebox.showerror(title, message)
    else:
        messagebox.showinfo(title, message)
    root.destroy()

# --- CORE DOWNLOAD & IMPORT LOGIC ---
def start_download(url, is_playlist, media_type):
    if not url:
        show_popup("Error", "URL khali chhe. Kripya link paste karo.")
        return
        
    project_name = project.GetName()
    base_path = r"D:\06_MEDIA\11_Music"
    
    # Smart Folder Organization: Project Name
    project_folder = os.path.join(base_path, project_name)
    
    # Audio vs Video subfolder check
    type_folder_name = "audio_music" if media_type == "Audio" else "video_music"
    download_path = os.path.join(project_folder, type_folder_name)
    
    if not os.path.exists(download_path):
        os.makedirs(download_path)

    downloaded_files = []

    def yt_hook(d):
        if d['status'] == 'finished':
            downloaded_files.append(d['info_dict'].get('_filename') or d['filename'])

    # Default common settings
    ydl_opts = {
        'quiet': True,        
        'no_warnings': True,
        'progress_hooks': [yt_hook],
    }
    
    # FIX: Check format based on user dropdown selection (NO FFmpeg required)
    if media_type == "Audio":
        ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio/best'
    else:
        # Request a single file that already contains both video and audio
        ydl_opts['format'] = 'best[ext=mp4]/best'
    
    # Playlist vs Single Video Logic
    if is_playlist:
        ydl_opts['noplaylist'] = False
        ydl_opts['outtmpl'] = f'{download_path}/%(playlist_title)s/%(title)s.%(ext)s'
    else:
        ydl_opts['noplaylist'] = True
        ydl_opts['outtmpl'] = f'{download_path}/%(title)s.%(ext)s'

    try:
        # Download Process
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)
            
        if not downloaded_files:
            show_popup("Error", "Koi navi file download thai nathi. URL check karo.")
            return

        # --- DAVINCI MEDIA POOL BIN SETUP ---
        root_folder = mediaPool.GetRootFolder()
        
        # Audio or Video distinct bin
        target_bin_name = "Downloaded_Music" if media_type == "Audio" else "Downloaded_Videos"
        
        target_bin = None
        for folder in root_folder.GetSubFolderList():
            if folder.GetName() == target_bin_name:
                target_bin = folder
                break
        if not target_bin:
            target_bin = mediaPool.AddSubFolder(root_folder, target_bin_name)
            
        final_bin = target_bin
        
        # Jo Playlist hoy, toh andar Sub-Bin banavo
        if is_playlist:
            first_file = downloaded_files
            playlist_name = os.path.basename(os.path.dirname(first_file))
            
            sub_bin = None
            for b in target_bin.GetSubFolderList():
                if b.GetName() == playlist_name:
                    sub_bin = b
                    break
            if not sub_bin:
                sub_bin = mediaPool.AddSubFolder(target_bin, playlist_name)
                
            final_bin = sub_bin

        # Bin set kari ne import karo
        mediaPool.SetCurrentFolder(final_bin)
        
        # Path string fix karva mate
        clean_files = [os.path.abspath(f) for f in downloaded_files]
        mediaPool.ImportMedia(clean_files)
        
        # --- THE SUCCESS NOTIFICATION ---
        show_popup("Download Success! ✅", f"Tamaru {media_type} perfectly Media Pool ma aavi gayu chhe!\n\nLocation: {download_path}")
        
    except Exception as e:
        show_popup("Download Error ❌", f"Download ma problem aavyo:\n\n{e}")

# --- DAVINCI NATIVE FUSION UI ---
def build_native_ui():
    win = dispatcher.AddWindow({
        'ID': 'MusicIntegrateWin',
        'Geometry': [ 200, 200, 500, 160 ],
        'WindowTitle': 'Music & Video Integrate',
    },
    ui.VGroup({'Spacing': 10}, [
        ui.Label({'Text': 'YouTube / Instagram ni link paste karo:', 'Weight': 0}),
        ui.LineEdit({'ID': 'UrlInput', 'Text': '', 'PlaceholderText': 'Paste link here...'}),
        ui.HGroup({'Weight': 0, 'Spacing': 10}, [
            ui.Label({'Text': 'Format:', 'Weight': 0}),
            ui.ComboBox({'ID': 'MediaTypeCombo'})
        ]),
        ui.HGroup({'Weight': 0, 'Spacing': 10}, [
            ui.Button({'ID': 'BtnSingle', 'Text': 'Download Single'}),
            ui.Button({'ID': 'BtnPlaylist', 'Text': 'Download Playlist'})
        ])
    ]))

    # Populate Combo Box
    combo = win.GetItems()['MediaTypeCombo']
    combo.AddItem("Audio Only")
    combo.AddItem("Video + Audio")

    # Button click actions
    def OnSingleClicked(ev):
        url = win.GetItems()['UrlInput'].Text
        media_choice = win.GetItems()['MediaTypeCombo'].CurrentText
        media_type = "Audio" if "Audio Only" in media_choice else "Video"
        
        start_download(url, False, media_type)
        dispatcher.ExitLoop() # Popup aavya pachi close thase

    def OnPlaylistClicked(ev):
        url = win.GetItems()['UrlInput'].Text
        media_choice = win.GetItems()['MediaTypeCombo'].CurrentText
        media_type = "Audio" if "Audio Only" in media_choice else "Video"
        
        start_download(url, True, media_type)
        dispatcher.ExitLoop() # Popup aavya pachi close thase
        
    def OnClose(ev):
        dispatcher.ExitLoop()

    # Events connect karva
    win.On.BtnSingle.Clicked = OnSingleClicked
    win.On.BtnPlaylist.Clicked = OnPlaylistClicked
    win.On.MusicIntegrateWin.Close = OnClose

    # UI Show karo
    win.Show()
    dispatcher.RunLoop()

if __name__ == "__main__":
    build_native_ui()