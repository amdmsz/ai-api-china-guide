"""
视频生成(异步)—— Veo 3.1(gemini-veo31),Sora API 关停后的替代。
Video generation (async): create -> poll -> download. Token in `media / media-gen` group.
Veo 3.1 is a top alternative after OpenAI's Sora API shutdown (2026-09-24).
    pip install requests
"""
import time, requests

BASE = "https://byesu.com"
H = {"Authorization": "Bearer sk-YOUR_TOKEN"}

# 1. 创建任务 / create task ($0.01875/sec)
task = requests.post(f"{BASE}/v1/videos", headers=H, json={
    "model": "gemini-veo31",
    "prompt": "Waves crashing on rocks, slow motion, cinematic, dusk light",
    "seconds": "6",
    "size": "1280x720",
}).json()

# 2. 轮询直到完成 / poll until done
while task["status"] not in ("completed", "failed"):
    time.sleep(5)
    task = requests.get(f"{BASE}/v1/videos/{task['id']}", headers=H).json()

# 3. 下载 mp4(失败自动退款) / download mp4 (auto-refund on failure)
if task["status"] == "completed":
    mp4 = requests.get(f"{BASE}/v1/videos/{task['id']}/content", headers=H)
    open("out.mp4", "wb").write(mp4.content)
    print("saved out.mp4")
