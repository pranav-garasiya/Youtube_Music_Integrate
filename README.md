# 🎵 Music Integrate for DaVinci Resolve

Music Integrate is a powerful, custom-built Python script designed exclusively for DaVinci Resolve Studio. It allows video editors to search, download, and auto-import music and videos directly from YouTube into their DaVinci Resolve Media Pool without ever leaving the editing timeline.

## 🌟 Key Features

* **DaVinci Native UI:** We utilized DaVinci Resolve's internal "Fusion UI" instead of standard application windows. This ensures the script natively matches DaVinci's dark theme, looking like a built-in part of the software.
* **Video & Audio Options:** The code features a dropdown menu. After pasting your link, you can easily select whether you want "Audio Only" or "Video + Audio".
* **No FFmpeg Dependency:** We configured yt-dlp to fetch formats where the video and audio are already merged together. If you want direct MP4/M4A formats, there is no need to deal with the hassle of installing FFmpeg.
* **Smart Folder Organization:** Depending on the media type, the script automatically generates audio_music or video_music folders after your project name, and will even create subfolders for playlists. The exact folder structure operates precisely as 11_Music -> Project -> audio_music/video_music -> Playlist.
* **Smart Media Pool Bin:** The plugin auto-creates a distinct bin named "Downloaded_Music" directly inside DaVinci Resolve.
* **Success Notification:** As soon as your video or audio is perfectly imported into DaVinci's Media Pool, a "Success! ✅" popup box will instantly appear on your screen.

## 🛠️ How It Was Built (Under the Hood)

For developers looking to understand the mechanics behind this plugin:
* **The API Bridge:** We used the DaVinci Resolve API (ImportMedia command) so that downloaded files bypass manual importing and enter your Media Pool directly from the background.
* **Bypassing UI Freezes:** Initially, threading with live progress bars caused the native Fusion UI to crash. We solved this by keeping the UI in a "wait/busy" state while downloading, completely avoiding the confusing "Ghost Mode" where the window disappears without feedback.
* **Automatic Cleanup:** Once the user receives the confirmation popup and clicks "OK", the plugin window safely and automatically closes itself.

## ⚙️ Prerequisites

To run this script, your system must have the following installed:

* **DaVinci Resolve Studio:** You must have DaVinci Resolve Studio, as it provides support for built-in Python scripting and Workflow Integrations. Note: The free version does not support the external Python API.
* **Python:** Python (versions between 3.6 to 3.10) must be installed on your PC.
* **yt-dlp Library:** Open your Command Prompt (CMD) and run this exact command: `pip install yt-dlp`.

## 📂 Installation Path

Once you have the `Music_Integrate.py` file, you need to place it in the DaVinci Resolve script folder so it can be executed directly from within the software.

| Operating System | Exact Folder Path |
| :--- | :--- |
| **Windows** | `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Scripts\Utility` |
| **macOS** | `Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Scripts/Utility` |

> **Pro Tip:** After placing the file, be sure to restart DaVinci Resolve. The ProgramData folder is usually hidden by default, so you will need to check (ON) "Hidden items" from the "View" tab in your file explorer to navigate there.

## 🚀 How to Use

1. Open DaVinci Resolve and start your project.
2. From the top menu, click on Workspace > Scripts > Music_Integrate, which will open a popup for pasting your link.
3. Paste the link of the YouTube playlist or video.
4. Choose either "Audio Only" or "Video + Audio" from the dropdown.
5. Click the "Download" button.
6. The script will handle the download in the background (during this time, the UI will stay in a "loading/busy" state for roughly 5-10 seconds as it processes).
7. You will receive a confirmation popup; once you click "OK", the plugin window will close.

## 📁 Folder Structure Overview

Your editing workspace will remain incredibly clear! This script manages file organization automatically. The local hard drive hierarchy will look exactly like this:

* `D:\06_MEDIA\11_Music\`
* `└── [Current Project Name]\`
* `    ├── audio_music\`
* `    │   └── [Playlist Name subfolder if applicable]\`
* `    │       └── Downloaded_Audio.m4a`
* `    └── video_music\`
* `        └── [Playlist Name subfolder if applicable]\`
* `            └── Downloaded_Video.mp4`

## ⚠️ Disclaimer

Please note that music from YouTube and Instagram is subject to copyright; it is crucial to be mindful of copyright strikes if you intend to use this music in commercial or client projects. This script is intended purely for personal workflow automation and testing purposes.
