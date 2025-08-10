import os
import re
import random
import praw
from gtts import gTTS
import whisper
from moviepy.editor import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip
import cv2


# === CONFIG SECTION ===
video = "random_clip.mp4"
audio = "audio.mp3"
output = "output.mp4"
final_output = "final.mp4"
video_path = 'background.mp4'  # Source video to clip from
transcriptFile = 'transcript.srt'
clip_length_sec = 100
client_id = ''
client_secret = ''
username = ''
subreddit = 'AskReddit'
post = 'post.txt'
srt_file_path = "subtitles.srt"


# === REDDIT FUNCTIONS ===
def connect_to_reddit():
    print("🔗 Connecting to Reddit API... Please wait! ⏳")
    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=username
    )


def clean_reddit_text(text, max_length=250):
    text = re.split(r'(?i)\bedit\b[:\-]', text)[0]
    text = re.sub(r'http\S+|www\.\S+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) > max_length:
        cut_idx = text.rfind(' ', 0, max_length)
        if cut_idx == -1:
            cut_idx = max_length
        text = text[:cut_idx] + "…"
    return text


def get_random_top_askreddit_post_and_comments(top_n=20, comment_limit=5):
    reddit = connect_to_reddit()
    subreddit_obj = reddit.subreddit(subreddit)
    posts = list(subreddit_obj.hot(limit=top_n))
    safe_posts = [p for p in posts if not p.over_18]
    if not safe_posts:
        return None, []
    random_post = random.choice(safe_posts)
    random_post.comments.replace_more(limit=None)
    comments = random_post.comments.list()
    sorted_comments = sorted(comments, key=lambda c: getattr(c, 'score', 0), reverse=True)
    post_title_clean = clean_reddit_text(random_post.title, max_length=150)
    top_comments_clean = [clean_reddit_text(c.body) for c in sorted_comments[:comment_limit]]
    print(f"✅ Fetched Reddit post: {post_title_clean[:60]}...")
    print(f"✅ Fetched top {len(top_comments_clean)} comments!")
    return post_title_clean, top_comments_clean


# === TTS ===
def genSentences(post_file_path, audio_out):
    print("🎤 Generating Text-to-Speech audio from post content...")
    with open(post_file_path, 'r', encoding='utf-8') as file:
        text = file.read()
    tts = gTTS(text=text, lang='en', slow=False)
    tts.save(audio_out)
    print(f"🎧 Audio saved as {audio_out}")


# === VIDEO FUNCTIONS ===
def getRandomPoint(video_source_path, clip_length_sec, clip_output):
    print("🎬 Extracting random video clip from source...")
    cap = cv2.VideoCapture(video_source_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    clip_length_frames = int(fps * clip_length_sec)
    max_start_frame = total_frames - clip_length_frames
    if max_start_frame <= 0:
        print("🚫 Video is too short. Aborting clip extraction.")
        cap.release()
        return
    start_frame = random.randint(0, max_start_frame)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(clip_output, fourcc, fps, (width, height))
    count = 0
    while count < clip_length_frames:
        ret, frame = cap.read()
        if not ret:
            break
        out.write(frame)
        count += 1
    out.release()
    cap.release()
    print(f"🎥 Video clip saved to {clip_output}")


def editVideos(video_path, audio_path, output_path):
    print("🔊 Merging video clip with audio...")
    cut_off = 0.3
    video_clip = VideoFileClip(video_path)
    audio_clip = AudioFileClip(audio_path)
    video_clip = video_clip.subclip(0, max(0, video_clip.duration - cut_off))
    audio_clip = audio_clip.subclip(0, max(0, audio_clip.duration - cut_off))
    video_clip = video_clip.subclip(0, audio_clip.duration)
    video_with_audio = video_clip.set_audio(audio_clip)
    video_with_audio.write_videofile(output_path, codec="libx264", audio_codec="aac")
    print(f"🔉 Output video saved as {output_path}")


# === SUBTITLES ===
def srt_time_to_seconds(timestamp):
    h, m, s_ms = timestamp.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse_srt(srt_path):
    with open(srt_path, "r", encoding="utf-8") as f:
        srt_text = f.read()
    pattern = re.compile(
        r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.+?)(?=\n\n|\Z)',
        re.DOTALL
    )
    subtitles = []
    for match in pattern.finditer(srt_text):
        start = srt_time_to_seconds(match.group(2))
        end = srt_time_to_seconds(match.group(3))
        text = match.group(4).replace('\n', ' ')
        subtitles.append((start, end, text))
    return subtitles


def add_subtitles_to_video(video_path, subtitle_path, output_path):
    print("✍️ Adding subtitles to the video...")
    video = VideoFileClip(video_path)
    subtitles = parse_srt(subtitle_path)

    subtitle_clips = []
    for start, end, text in subtitles:
        txt_clip = (
            TextClip(text, fontsize=100, color='white',
                     font="Komika-Axis",
                     stroke_color='black', stroke_width=5)
            .set_start(start)
            .set_end(end)
            .set_position('center')
        )
        subtitle_clips.append(txt_clip)

    final_video = CompositeVideoClip([video, *subtitle_clips])
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")
    print(f"✅ Final video with subtitles saved as {output_path}")


# === WHISPER TRANSCRIPTION ===
model = whisper.load_model("base")


def format_timestamp(seconds: float) -> str:
    millis = int(seconds * 1000)
    hours = millis // (3600 * 1000)
    minutes = (millis % (3600 * 1000)) // (60 * 1000)
    secs = (millis % (60 * 1000)) // 1000
    milliseconds = millis % 1000
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"


def transcribe(audio_path, srt_output_path):
    print("📝 Transcribing audio to generate subtitles...")
    result = model.transcribe(audio_path, word_timestamps=True)
    with open(srt_output_path, "w", encoding="utf-8") as srt_file:
        count = 1
        for segment in result['segments']:
            for word_info in segment['words']:
                start_time = word_info['start']
                end_time = word_info['end']
                word = word_info['word']
                srt_file.write(f"{count}\n")
                srt_file.write(f"{format_timestamp(start_time)} --> {format_timestamp(end_time)}\n")
                srt_file.write(f"{word}\n\n")
                count += 1
    print(f"🗂️ Subtitles saved as {srt_output_path}")
    return srt_output_path


# === CLEANUP ===
def cleanup():
    print("🧹 Cleaning up temporary files...")
    for f in [video, audio, output, srt_file_path, post]:
        if os.path.exists(f):
            os.remove(f)
            print(f"🗑️ Deleted {f}")


# === MAIN PIPELINE ===
try:
    print("👋 Welcome! Starting Youtube Short Generator... 🚀🔥\n")

    # Step 1: Reddit post + comments
    post_title, top_comments = get_random_top_askreddit_post_and_comments()
    if not post_title:
        raise ValueError("No Reddit post found.")
    with open(post, "w", encoding="utf-8") as f:
        f.write(f"{post_title}\n\n")
        for comment in top_comments:
            f.write(f"{comment}\n\n")
    print(f"💾 Saved Reddit content to {post}\n")

    # Step 2: Generate TTS
    genSentences(post, audio)

    # Step 3: Create random video clip
    getRandomPoint(video_path, clip_length_sec, video)

    # Step 4: Merge with audio
    editVideos(video, audio, output)

    # Step 5: Transcribe
    subtitle_path = transcribe(audio, srt_file_path)

    # Step 6: Add subtitles
    add_subtitles_to_video(output, subtitle_path, final_output)

    # Step 7: Cleanup
    cleanup()

    print("\n🎉🎉🎉 Workflow complete! Your final video is ready: 🎥", final_output)
    print("🔥🔥🔥 Enjoy your viral Reddit video! 🚀💥")

except Exception as e:
    import traceback
    print("❌ Oops! An error occurred:")
    traceback.print_exc()
