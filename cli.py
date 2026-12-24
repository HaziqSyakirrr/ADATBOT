"""PART: WAN IMRAN. Text-only backup for the demo. Run with: python cli.py"""
from adatbot import AdatBot

bot = AdatBot()
pending = None
print("ADATBOT. Type a question in English or Malay. Type 'quit' to stop.")
while True:
    try:
        text = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if text.lower() in ("quit", "exit", "keluar"):
        break
    if not text:
        continue
    reply = bot.reply(text, pending=pending)
    print("ADATBOT:", reply.text)
    for letter, option in zip("AB", reply.options):
        print(f"  {letter}. {option['question_' + reply.lang]}")
    for source in reply.sources:
        print(f"  Source: {source['title']} ({source['url']})")
    pending = [o["id"] for o in reply.options] or None
