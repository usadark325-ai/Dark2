# VPS Hosting Guide

## Setup on Linux / Ubuntu VPS
```bash
sudo apt update && sudo apt install -y python3-pip ffmpeg espeak
pip3 install -r requirements.txt
python3 main.py
```

## Run in Background (screen / tmux)
```bash
screen -S hoster
python3 main.py
# Press Ctrl+A then D to detach
```
