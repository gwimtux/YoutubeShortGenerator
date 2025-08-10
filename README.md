# 🎥🔥 Reddit Video Comment Generator 🎙️💬

This Python project automates the creation of **short, viral-style videos** 🎯 featuring **top Reddit AskReddit posts and comments** 🗨️, with **Text-to-Speech narration** 🎤 and **word-by-word subtitles** 📝.

It grabs Reddit content, turns it into speech, splices it over a random clip from a chosen video 🎬, transcribes the audio for perfect subtitles, and outputs a **ready-to-share final video** 🚀.

---

## ✨ Features

- 🔍 **Fetch trending Reddit posts** & top comments via PRAW API.
- ✂️ **Clean & trim** Reddit text to keep it snappy.
- 🗣️ **TTS with gTTS** for natural voice output.
- 🎞️ **Extract random video clips** using OpenCV.
- 🎼 **Merge audio + video** with MoviePy.
- 🤖 **Auto-transcribe** with OpenAI Whisper.
- 💬 **Generate SRT subtitles** & overlay them in style.
- 🧹 **Auto-cleanup** temp files after completion.

---

## ⚙️ Requirements

- 🐍 Python **3.7+**
- 🛠️ System **ffmpeg** installed (required by MoviePy & Whisper)
- 🌐 Internet access (for TTS & Reddit API)

---



> [IMPORTANT]
> Make sure to download a *vertical video* for `background.mp4` because the script does not crop or resize the video to fit.
> Using horizontal or landscape videos may cause improper framing in the final output.
> 
> Example vertical video you can use as background: https://www.youtube.com/watch?v=tCBOhczn6Ok


## 📥 Installation

### 1️⃣ Clone this repo

```git clone https://github.com/yourusername/reddit-video-generator.git```
```cd reddit-video-generator```


### 2️⃣ Install dependencies

```pip install -r requirements.txt```

---

## 🗂️ `requirements.txt`

```praw```
```gTTS```
```opencv-python```
```moviepy```
```openai-whisper```


*(Note: `ffmpeg` must be installed separately on your system)*

---

## 3️⃣ Set up Reddit API credentials

- Go to [Reddit Apps](https://www.reddit.com/prefs/apps)  
- Create an **app** → choose **"script"**
- Copy your:
  - `client_id` 🔑
  - `client_secret` 🗝️
  - `username` 👤
- Paste them in the script inside the **Config Section**.

---

## 🎬 Usage

Run everything with just **one command**:

```python3 main.py```


---

## 📌 What Happens When You Run It

1. 🔹 Fetch random **AskReddit** post + comments.
2. 🔹 Save text locally ➡️ Generate TTS audio 🎤.
3. 🔹 Extract **100s random clip** from your source video 🎥.
4. 🔹 Sync audio + video seamlessly.
5. 🔹 Transcribe audio to generate perfect **Word-by-Word SRT Subtitles** 📝.
6. 🔹 Overlay subtitles in **large, bold style** ✨.
7. 🔹 Output: `final.mp4` 🎯.
8. 🔹 Delete all temporary files 🧹.

---

## 📝 Notes

- 🎨 The subtitle font (`Komika-Axis`) must be installed on your device — you can change it in code.
- 🗣️ Google TTS (`gTTS`) requires internet connection.
- ⚡ Whisper defaults to **base model** — adjust if you want faster or more accurate results.
- ⚠️ Make sure your source video file path (`video_path`) is correct!

---

## 🏆 License

MIT License — Use Freely, Create Freely 🙌💡

---

🚀 **Ready? Just run:**

```python3 main.py```


💥 Sit back and watch your **viral Reddit video** get made automatically! 🎯🔥