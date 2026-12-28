"""Kopplar fotona i index.html till filmerna på YouTube. Körs av .github/workflows/filmer.yml.
En film hör till ett foto när bildtexten har alla hashtaggar i fotots data-tagg. filmer.json minns länkarna."""
import json, re, sys, urllib.request
import xml.etree.ElementTree as ET

KANALER = {"sv": "UC61jBdBN8YyA-ZEfcLEq6tw", "en": "UCJfPiit3JWH9DuJ-XtzTQEw"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}

sida = open("index.html", encoding="utf-8").read()
filmer = json.load(open("filmer.json", encoding="utf-8"))
delar = dict(zip(("sv", "en"), sida.split('<section class="en"')))
fel = 0
for sprak, kanal in KANALER.items():
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={kanal}", timeout=30) as svar:
            flode = ET.fromstring(svar.read())
    except Exception as e:
        print("Kunde inte läsa flödet", sprak, e); fel += 1; continue
    fotot = re.findall(r'data-foto="([^"]+)" data-tagg="([^"]+)"', delar[sprak])
    for film in reversed(flode.findall("a:entry", NS)):  # äldst först, så att den nyaste vinner
        id_ = film.findtext("yt:videoId", "", NS)
        taggar = set(re.findall(r"#\w+", film.findtext("m:group/m:description", "", NS).lower()))
        for foto, krav in fotot:
            if re.fullmatch(r"[\w-]{11}", id_) and set(krav.split()) <= taggar:
                filmer[foto] = id_
for foto, id_ in filmer.items():
    sida = re.sub(rf'<a (?:href="[^"]*" )?data-foto="{re.escape(foto)}"', f'<a href="https://www.youtube.com/shorts/{id_}" data-foto="{foto}"', sida)
open("index.html", "w", encoding="utf-8").write(sida)
json.dump(filmer, open("filmer.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(filmer)
sys.exit(1 if fel == len(KANALER) else 0)
