from bs4 import BeautifulSoup
import csv
from pathlib import Path

htmlPath = Path(input("HTML file path: ").strip().strip("'\"")).expanduser()
csvPath = htmlPath.with_suffix(".csv")

with open(htmlPath, "r", encoding="utf-8") as htmlFile:
    soup = BeautifulSoup(htmlFile, "html.parser")

seenMessages = set()
messageCount = 0

with open(csvPath, "w", newline="", encoding="utf-8") as csvFile:
    writer = csv.writer(csvFile)
    writer.writerow(["Sender", "Message", "Timestamp"])

    for message in soup.select("body > div.message"):

        sender = message.select_one("span.sender")
        timestamp = message.select_one("span.timestamp a")

        if sender is None or timestamp is None:
            continue

        messageID = timestamp.get("href")

        if messageID and messageID in seenMessages:
            continue

        # Remove nested replies and reactions
        for element in message.select(
            ".replies, .tapbacks, .translated"
        ):
            element.decompose()

        bubbles = message.select("span.bubble")

        text = "\n".join(
            bubble.get_text() for bubble in bubbles
        ).strip()

        if not text:
            continue

        writer.writerow([
            sender.get_text(strip=True),
            text,
            timestamp.get_text(strip=True)
        ])

        if messageID:
            seenMessages.add(messageID)

        messageCount += 1

print(f"Exported {messageCount} messages!")
print(f"CSV saved to: {csvPath}")