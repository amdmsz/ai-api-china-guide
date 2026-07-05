"""
图片生成(文生图)—— gpt-image-2 / nano-banana-2 / seedream-4.5 ...
Image generation. Token must be in the `media / media-gen` group.
    pip install requests
"""
import base64, requests

resp = requests.post(
    "https://byesu.com/v1/images/generations",
    headers={"Authorization": "Bearer sk-YOUR_TOKEN"},
    json={
        "model": "gpt-image-2",              # $0.01/张
        "prompt": "A golden retriever running through a wheat field at dusk, cinematic",
        "size": "1024x1024",                 # 宽x高;长边 ~1024=1K, ~2048=2K, ~3840=4K
    },
).json()

# 同步返回 base64 / base64 returned synchronously
open("out.png", "wb").write(base64.b64decode(resp["data"][0]["b64_json"]))
print("saved out.png")

# 图生图(参考图)走 /v1/images/edits(multipart, image 文件字段可多张):
# image-to-image: POST /v1/images/edits with `image` file field (multiple allowed)
