"""Собирает feed.xml (лента для Apple Podcasts) из episodes.json.
Запуск из корня репозитория: python tools/build_feed.py
Длительность и размер берутся из mp3 (нужен ffprobe)."""
import json, os, subprocess
from email.utils import format_datetime
from datetime import datetime
from xml.sax.saxutils import escape

BASE = "https://promenadgo.github.io/promenadego-podcast/"
SHOW = {
    "title": "ПроменадГо: истории в дорогу",
    "author": "ПроменадГо",
    "site": "https://promenadego.com",
    "email": "anbbmm0@gmail.com",  # Aleks 20.12: для подтверждения в Spotify, публично
    "summary": ("ПроменадГо — библиотека сюжетных аудиоисторий-аудиогидов в дорогу и на прогулку путешественникам. "
                "Пешие истории ведут по маршруту с интересными местами.\n\n"
                "Каждую историю команда проекта создает сама: выбирает события, героев и маршрут. "
                "Нейросети помогают нам собирать материал, озвучивать текст, создавать музыку и обложки. "
                "Сюжет, проверку фактов, вычитку и редактуру мы делаем сами. "
                "В каждую историю вложены наше время, силы, любовь к этим местам и интересным сюжетам.\n\n"
                "В подкасте бесплатное начало каждой истории, полная версия на promenadego.com"),
}
AI = "Голос рассказчика синтезирован."

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return int(float(out))

def item(e):
    d = duration(e["file"]); size = os.path.getsize(e["file"])
    img = f'\n    <itunes:image href="{BASE}{escape(e["image"])}"/>' if e.get("image") else ""
    desc = f'{e["text"]}\n\n{AI}\nПолная версия: {e["story_url"]}?src=podcast'
    return f"""  <item>
    <title>{escape(e["title"])}</title>
    <guid isPermaLink="false">{escape(e["id"])}</guid>
    <pubDate>{format_datetime(datetime.fromisoformat(e["date"]))}</pubDate>
    <link>{escape(e["story_url"])}?src=podcast</link>
    <description>{escape(desc)}</description>
    <enclosure url="{BASE}{escape(e["file"])}" length="{size}" type="audio/mpeg"/>
    <itunes:duration>{d}</itunes:duration>
    <itunes:episodeType>full</itunes:episodeType>{img}
    <itunes:explicit>false</itunes:explicit>
  </item>"""

def main():
    eps = sorted(json.load(open("episodes.json", encoding="utf-8")), key=lambda e: e["date"], reverse=True)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{escape(SHOW["title"])}</title>
  <link>{SHOW["site"]}</link>
  <atom:link href="{BASE}feed.xml" rel="self" type="application/rss+xml"/>
  <language>ru</language>
  <description>{escape(SHOW["summary"])}</description>
  <itunes:author>{escape(SHOW["author"])}</itunes:author>
  <itunes:owner><itunes:name>{escape(SHOW["author"])}</itunes:name><itunes:email>{SHOW["email"]}</itunes:email></itunes:owner>
  <itunes:image href="{BASE}cover.jpg"/>
  <itunes:category text="History"/>
  <itunes:category text="Society &amp; Culture"/>
  <itunes:explicit>false</itunes:explicit>
  <itunes:type>episodic</itunes:type>
{chr(10).join(item(e) for e in eps)}
</channel>
</rss>
"""
    open("feed.xml", "w", encoding="utf-8").write(xml)
    print(f"feed.xml: {len(eps)} выпуск(ов)")

if __name__ == "__main__":
    main()
