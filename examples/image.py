"""
图片生成（文生图 1K/2K/4K 同价）—— gpt-image-2.5 ($0.009/张) / gemini-3.1-flash-image-ultra ($0.007/张)
/ gemini-nano-banana-2.1-ultra ($0.008/张) / gemini-nano-banana-3-ultra ($0.01/张).
Image generation ( verified 2026-12-11 ). Token must be created in the `media / media-gen` group.
    pip install requests
"""
import base64
import requests

resp = requests.post(
    "https://byesu.com/v1/images/generations",
    headers={"Authorization": "Bearer sk-YOUR_TOKEN"},
    json={
        "model": "gpt-image-2.5",  # $0.009/image (1K / 2K / 4K flat rate as of 2026-12-11)
        "prompt": "A minimalist architectural courtyard at dusk, soft warm lighting, sharp 4K detail",
        "size": "1024x1024",
    },
    timeout=120,
)
resp.raise_for_status()
data = resp.json()

open("out.png", "wb").write(base64.b64decode(data["data"][0]["b64_json"]))
print("saved out.png")

# 图生图（参考图编辑）走 POST /v1/images/edits（multipart/form-data, image 字段可传参考图）
