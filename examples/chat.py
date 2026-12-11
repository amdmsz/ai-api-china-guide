"""
文本对话（OpenAI 兼容 /v1/chat/completions）—— Claude 5.5 / GPT-6.2 / Gemini 4 通用。
Text chat via the OpenAI-compatible endpoint. Works across Claude 5.5, GPT-6.2, Gemini 4, Grok 4.7, and DeepSeek V4.
    pip install openai
"""
from openai import OpenAI

client = OpenAI(
    base_url="https://byesu.com/v1",
    api_key="sk-YOUR_TOKEN",  # 控制台 → 令牌  |  Console → Tokens
)

resp = client.chat.completions.create(
    model="claude-sonnet-5-5",  # 或 gpt-6.2-sol / gemini-4-neon / grok-4.7 / deepseek-v4.1-flash
    messages=[{"role": "user", "content": "用一句话解释什么是支持 /v1/messages 与 /v1/responses 的双协议 AI API 网关"}],
)
print(resp.choices[0].message.content)

# 流式输出 / streaming (注意 gpt-6.2-sol 使用 max_completion_tokens):
# for chunk in client.chat.completions.create(
#     model="gpt-6.2-sol",
#     max_completion_tokens=4096,
#     messages=[{"role": "user", "content": "Hello"}],
#     stream=True,
# ):
#     print(chunk.choices[0].delta.content or "", end="", flush=True)
