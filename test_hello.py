from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()
message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=50,
    messages=[{"role": "user", "content": 'Reply with exactly one word: "hello"'}],
)
print(message.content[0].text)
