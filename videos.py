"""Escribe videos.json con los últimos vídeos largos del canal (RSS público de YouTube, sin claves)."""
import json
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

CANAL = "UCqS8QJ0LyMIo4mz0D9Q_AFA"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


class SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def es_short(vid):
    # /shorts/<id> responde 200 si es Short y redirige (303) si es un vídeo normal
    try:
        return urllib.request.build_opener(SinRedireccion).open(f"https://www.youtube.com/shorts/{vid}").status == 200
    except urllib.error.HTTPError:
        return False


raiz = ET.fromstring(urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}").read())
videos = []
for e in raiz.findall("a:entry", NS):
    vid = e.find("yt:videoId", NS).text
    if not es_short(vid):
        videos.append({"id": vid, "titulo": e.find("a:title", NS).text, "fecha": e.find("a:published", NS).text[:10]})
    if len(videos) == 8:
        break
assert videos, "el RSS no ha devuelto vídeos"
with open("videos.json", "w", encoding="utf-8") as f:
    json.dump(videos, f, ensure_ascii=False, indent=1)
print(len(videos), "vídeos")
