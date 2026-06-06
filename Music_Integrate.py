import sys
import os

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

# --- CORE DOWNLOAD & IMPORT LOGIC ---
def start_download(url, is_playlist):
    if not url:
        print("URL khali chhe. Download cancel karyu.")
        return
        
    project_name = project.GetName()
    base_path = r"D:\06_MEDIA\11_Music"
    download_path = os.path.join(base_path, project_name)
    
    if not os.path.exists(download_path):
        os.makedirs(download_path)

    # Download thayeli files ne track karva mate list
    downloaded_files = []

    def yt_hook(d):
        if d['status'] == 'finished':
            # File download thai jay etle teno exact path list ma add karvo
            downloaded_files.append(d['info_dict'].get('_filename') or d['filename'])

    # yt-dlp na common settings
    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'quiet': True,        
        'no_warnings': True,
        'progress_hooks': [yt_hook],
    }
    
    # Playlist vs Single Video Logic
    if is_playlist:
        ydl_opts['noplaylist'] = False
        # Playlist mate subfolder banavvanu template
        ydl_opts['outtmpl'] = f'{download_path}/%(playlist_title)s/%(title)s.%(ext)s'
        print(f"Downloading Playlist to: {download_path}... (Thodi rah jovo)")
    else:
        ydl_opts['noplaylist'] = True
        ydl_opts['outtmpl'] = f'{download_path}/%(title)s.%(ext)s'
        print(f"Downloading Single Video to: {download_path}... (Thodi rah jovo)")

    try:
        # Download Process
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)
            
        if not downloaded_files:
            print("Error: Koi navi file download thai nathi.")
            return

        # --- DAVINCI MEDIA POOL BIN SETUP ---
        root_folder = mediaPool.GetRootFolder()
        subfolders = root_folder.GetSubFolderList()
        
        target_bin_name = "Downloaded_Music"
        target_bin = None
        for folder in subfolders:
            if folder.GetName() == target_bin_name:
                target_bin = folder
                break
        if not target_bin:
            target_bin = mediaPool.AddSubFolder(root_folder, target_bin_name)
            
        final_bin = target_bin
        
        # Jo Playlist hoy, toh 'Downloaded_Music' ni andar Sub-Bin banavo
        if is_playlist:
            # First file na folder nu naam j playlist nu naam hase
            first_file = downloaded_files
            playlist_name = os.path.basename(os.path.dirname(first_file))
            
            sub_bins = target_bin.GetSubFolderList()
            sub_bin = None
            for b in sub_bins:
                if b.GetName() == playlist_name:
                    sub_bin = b
                    break
            if not sub_bin:
                sub_bin = mediaPool.AddSubFolder(target_bin, playlist_name)
                
            final_bin = sub_bin

        # Bin set kari ne import karo
        mediaPool.SetCurrentFolder(final_bin)
        
        # Path string fix karva mate (DaVinci API mate proper formats)
        clean_files = [os.path.abspath(f) for f in downloaded_files]
        mediaPool.ImportMedia(clean_files)
        
        print("Success: Music perfectly Media Pool ma aavi gayu chhe!")
        
    except Exception as e:
        print(f"Download Error: {e}")

# --- DAVINCI NATIVE FUSION UI ---
def build_native_ui():
    # DaVinci ni dark theme vali native window
    win = dispatcher.AddWindow({
        'ID': 'MusicIntegrateWin',
        'Geometry': [ 200, 200, 500, 130 ],
        'WindowTitle': 'Music Integrate',
    },
    ui.VGroup({'Spacing': 10}, [
        ui.Label({'Text': 'YouTube / Instagram ni link paste karo:', 'Weight': 0}),
        ui.LineEdit({'ID': 'UrlInput', 'Text': '', 'PlaceholderText': 'Paste link here...'}),
        ui.HGroup({'Weight': 0, 'Spacing': 10}, [
            ui.Button({'ID': 'BtnSingle', 'Text': 'Download Single Song'}),
            ui.Button({'ID': 'BtnPlaylist', 'Text': 'Download Entire Playlist'})
        ])
    ]))

    # Button click actions
    def OnSingleClicked(ev):
        url = win.GetItems()['UrlInput'].Text
        win.Hide()
        start_download(url, False)
        dispatcher.ExitLoop()

    def OnPlaylistClicked(ev):
        url = win.GetItems()['UrlInput'].Text
        win.Hide()
        start_download(url, True)
        dispatcher.ExitLoop()
        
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