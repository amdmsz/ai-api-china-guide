"""
文本对话(OpenAI 兼容)—— Claude / GPT / Gemini 通用。
Text chat via the OpenAI-compatible endpoint. Works for Claude / GPT / Gemini.
    pip install openai
"""
from openai import OpenAI

client = OpenAI(
    base_url="https://byesu.com/v1",
    api_key="sk-YOUR_TOKEN",  # 控制台 → 令牌  |  Console → Tokens
)

resp = client.chat.completions.create(
    model="claude-sonnet-5",  # 或 gpt-5.5 / gemini-3.1-pro-preview ...
    messages=[{"role": "user", "content": "用一句话解释什么是 API 中转站"}],
)
print(resp.choices[0].message.content)

# 流式输出 / streaming:
# for chunk in client.chat.completions.create(model="gpt-5.5",
#         messages=[{"role": "user", "content": "hi"}], stream=True):
#     print(chunk.choices[0].delta.content or "", end="", flush=True)
