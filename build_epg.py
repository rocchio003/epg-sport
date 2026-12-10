import gzip, io, re, unicodedata, urllib.request
import xml.etree.ElementTree as ET

BASE = "https://epgshare01.online/epgshare01/epg_ripper_{}.xml.gz"

# Fonti diverse da epgshare01
SOURCES = {"OPENUK": "https://www.open-epg.com/files/unitedkingdom.xml.gz"}

# (id nella lista, nome, file EPG, id originale)
CHANNELS = [
    ('rai-1.it', 'RAI 1', 'IT1', 'Rai.1.HD..101.it'),
    ('rai-sport-plus.it', 'RAI Sport+', 'IT1', 'RAI.Sport...227.it'),
    ('sky-sport-calcio.it', 'Sky Sport Calcio', 'IT1', 'Sky.Sport.Calcio.it'),
    ('sky-sport-arena.it', 'Sky Sport Arena', 'IT1', 'Sky.Sport.Arena.it'),
    ('sky-sport-f1.it', 'Sky Sport F1', 'IT1', 'Sky.Sport.F1.it'),
    ('sky-sport-nba.it', 'Sky Sport Nba', 'IT1', 'Sky.Sport.NBA.it'),
    ('sky-sport-max.it', 'Sky Sport Max', 'IT1', 'Sky.Sport.Max.it'),
    ('sky-sport-uno.it', 'Sky Sport Uno', 'IT1', 'Sky.Sport.Uno.it'),
    ('sky-sport-mix.it', 'Sky Sport MIX', 'IT1', 'Sky.Sport.Mix.it'),
    ('dazn-italia.it', 'DAZN Italia', 'IT1', 'DAZN.1.it.it'),
    ('sky-sports-football.uk', 'Sky Sports Football', 'UK1', 'Sky.Sports.Football.HD.uk'),
    ('premier-sports-2.uk', 'Premier Sports 2', 'UK1', 'Premier.Sports.2.HD.uk'),
    ('premier-sports-1.uk', 'Premier Sports 1', 'UK1', 'Premier.Sports.1.HD.uk'),
    ('sky-sports-cricket.uk', 'Sky Sports Cricket', 'UK1', ''),
    ('sky-sports-main-event.uk', 'Sky Sports Main Event', 'UK1', ''),
    ('sky-sports-action.uk', 'Sky Sports Action', 'UK1', ''),
    ('sky-sports-premier-league.uk', 'Sky Sports Premier League', 'UK1', ''),
    ('sky-sports-plus.uk', 'Sky Sports+', 'UK1', ''),
    ('tnt-sports-1.uk', 'TNT Sports 1', 'UK1', 'TNT.Sports.1.HD.uk'),
    ('tnt-sports-2.uk', 'TNT Sports 2', 'UK1', 'TNT.Sports.2.HD.uk'),
    ('tnt-sports-3.uk', 'TNT Sports 3', 'UK1', 'TNT.Sports.3.HD.uk'),
    ('tnt-sports-4.uk', 'TNT Sports 4', 'UK1', 'TNT.Sports.4.HD.uk'),
    ('premier-sports-1-roi.ie', 'Premier Sports 1 ROI', 'IE1', 'Premier.Sports.1.HD.ie'),
    ('canal-11.pt', 'Canal 11', 'PT1', 'Canal.11.HD.pt'),
    ('dazn-portugal.pt', 'DAZN Portugal', 'PT1', 'DAZN.1.pt'),
    ('sport-tv1.pt', 'Sport TV1', 'PT1', 'SPORT.TV1.HD.pt'),
    ('sport-tv2.pt', 'Sport TV2', 'PT1', 'SPORT.TV2.HD.pt'),
    ('sport-tv3.pt', 'Sport TV3', 'PT1', 'SPORT.TV3.HD.pt'),
    ('dazn-deutsch.de', 'DAZN Deutsch', 'DE1', 'DAZN.de'),
    ('sky-sport-bundesliga-uhd.de', 'Sky Sport Bundesliga UHD', 'DE1', 'Sky.Sport.Bundesliga.UHD.de'),
    ('sky-sport-top-event.de', 'Sky Sport Top Event', 'DE1', 'Sky.Sport.Top.Event.de'),
    ('sky-sport-bundesliga-1.de', 'Sky Sport Bundesliga 1', 'DE1', 'Sky.Sport.Bundesliga.1.de'),
    ('magenta-sport-1.de', 'Magenta Sport 1', 'DE1', ''),
    ('dr-1.dk', 'DR 1', 'DK1', 'DR1.dk'),
    ('tv3-sport.dk', 'TV3 Sport', 'DK1', 'TV3.SPORT.dk'),
    ('tv2-sport.dk', 'TV2 Sport', 'DK1', ''),
    ('tv3-plus.dk', 'TV3+', 'DK1', 'TV3+.dk'),
    ('canal-plus-sport-3.pl', 'CANAL+ Sport 3', 'PL1', 'CANAL+.Sport.3.HD.pl'),
    ('polsat-sport-1.pl', 'Polsat Sport 1', 'PL1', ''),
    ('polsat-sport-2.pl', 'Polsat Sport 2', 'PL1', ''),
    ('tvp-sport.pl', 'TVP Sport', 'PL1', 'TVP.Sport.HD.pl'),
    ('s-sport.tr', 'S Sport', 'TR1', ''),
    ('s-sport-2.tr', 'S Sport 2', 'TR1', ''),
    ('tv100.tr', 'TV100', 'TR1', ''),
    ('srf-2.ch', 'SRF 2', 'CH1', 'SRF.zwei.ch'),
    ('orf-1.at', 'ORF 1', 'AT1', 'ORF.1.at'),
    ('max-sport-1.bg', 'MAX Sport 1', 'BG1', 'MAX.Sport.1.bg'),
    ('arena-premium-2.hr', 'Arena Premium 2', 'HR1 RS1', 'Arena.Premium.2.HD.(RS).rs'),
    ('arena-sport-4.hr', 'Arena Sport 4', 'HR1 RS1', 'Arena.Sport.4.HD.hr'),
    ('sportklub-1.hr', 'SportKlub 1', 'HR1 RS1', ''),
    ('tsn-1.ca', 'TSN 1', 'CA2', 'TSN.1.ca2'),
    ('tsn-2.ca', 'TSN 2', 'CA2', ''),
    ('tsn-3.ca', 'TSN 3', 'CA2', ''),
    ('espn-premium.ar', 'ESPN Premium', 'AR1', 'Canal.ESPN.(Argentina).ar'),
    ('tyc-sports.ar', 'TyC Sports', 'AR1', 'Canal.TyC.Sports.ar'),
    ('bein-sports-2.be', 'beIN Sports 2', 'BEIN1', ''),
    ('bein-sports-3.be', 'beIN Sports 3', 'BEIN1', ''),
]

# Fonti di riserva per i canali non trovati nella principale
EXTRA = {"UK1": "OPENUK", "HR1 RS1": "SPORTKLUB1", "TR1": "TR3"}
CHANNELS = [(m, n, f"{c} {EXTRA.get(c, '')}".strip(), o) for m, n, c, o in CHANNELS]

# Nomi alternativi: aggiungi qui i canali che finiscono in report.txt
ALIASES = {
    "polsat-sport-1.pl": ["Polsat Sport", "Polsat Sport HD"],
    "polsat-sport-2.pl": ["Polsat Sport Extra"],
    "magenta-sport-1.de": ["MagentaSport 1", "MagentaSport"],
    "rai-sport-plus.it": ["Rai Sport", "Rai Sport HD"],
    "sky-sports-plus.uk": ["Sky Sports Plus", "Sky Sports+"],
    "sky-sports-action.uk": ["Sky Sports Action HD"],
    "tv2-sport.dk": ["TV 2 Sport"],
    "sportklub-1.hr": ["SK 1", "Sport Klub 1"],
    "espn-premium.ar": ["ESPN Premium"],
}

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\((rs|argentina)\)", " ", s).replace("+", " plus ")
    words = re.findall(r"[a-z0-9]+", s)
    return "".join(w for w in words if w not in ("hd", "fhd", "uhd", "sd"))

def id_name(cid):
    return re.sub(r"\.[a-z]{2}\d?$", "", cid)

def load(code):
    req = urllib.request.Request(SOURCES.get(code) or BASE.format(code), headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=180).read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return ET.fromstring(data)

def main():
    found, programmes, hints = {}, [], {}
    for code in list(dict.fromkeys(
        [c for ch in CHANNELS for c in ch[2].split() if c not in EXTRA.values()]
        + [c for v in EXTRA.values() for c in v.split()])):
        try:
            root = load(code)
        except Exception as e:
            print("ERRORE", code, e)
            continue
        progs = {}
        for p in root.iter("programme"):
            progs.setdefault(p.get("channel"), []).append(p)
        index = {}
        for c in root.iter("channel"):
            cid = c.get("id")
            if cid not in progs:
                continue
            for n in [id_name(cid)] + [d.text or "" for d in c.findall("display-name")]:
                index.setdefault(norm(n), cid)
        for my, name, codes, old in CHANNELS:
            if my in found or code not in codes.split():
                continue
            src = old if old in progs else None
            for n in [name, id_name(old)] + ALIASES.get(my, []):
                src = src or (index.get(norm(n)) if n else None)
            if not src:
                key = norm(name)[:6]
                hints.setdefault(my, set()).update(
                    cid for n, cid in index.items() if key in n)
            if src:
                found[my] = (name, src)
                for p in progs[src]:
                    attrs = dict(p.attrib, channel=my)
                    new = ET.Element("programme", attrs)
                    new.extend(list(p))
                    programmes.append(new)

    if not found:
        raise SystemExit("Nessun canale trovato: guida non aggiornata")
    tv = ET.Element("tv")
    for my, (name, _) in found.items():
        c = ET.SubElement(tv, "channel", id=my)
        ET.SubElement(c, "display-name").text = name
    tv.extend(programmes)
    with gzip.open("guide.xml.gz", "wb") as f:
        ET.ElementTree(tv).write(f, encoding="utf-8", xml_declaration=True)

    with open("report.txt", "w", encoding="utf-8") as f:
        f.write(f"Con guida: {len(found)}/{len(CHANNELS)}\n\nSENZA GUIDA:\n")
        f.writelines(f"- {n} ({c})\n" for m, n, c, _ in CHANNELS if m not in found)
        f.write("\nPOSSIBILI CANDIDATI:\n")
        f.writelines(f"- {n}: {', '.join(sorted(hints.get(m, []))[:12]) or 'nessuno'}\n"
                     for m, n, _, _ in CHANNELS if m not in found)
        f.write("\nABBINAMENTI:\n")
        f.writelines(f"- {n} <- {s}\n" for n, s in found.values())
    print(open("report.txt", encoding="utf-8").read())

if __name__ == "__main__":
    main()
