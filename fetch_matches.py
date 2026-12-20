# -*- coding: utf-8 -*-
"""
يجمع مباريات كرة القدم ويكتب matches.json
  ١) الدوريات الأوروبية  — openfootball (مجاني، بدون مفتاح)
  ٢) الدوريات العربية    — API-Football (مفتاح مجاني عبر APIFOOTBALL_KEY)
"""
import json, os, time, urllib.request, urllib.error, urllib.parse, datetime

OPEN_BASE = "https://raw.githubusercontent.com/openfootball/football.json/master/"
LEAGUES = [
    ("2025-26", "en.1", "الدوري الإنجليزي"),
    ("2025-26", "es.1", "الدوري الإسباني"),
    ("2025-26", "de.1", "الدوري الألماني"),
    ("2025-26", "it.1", "الدوري الإيطالي"),
    ("2025-26", "fr.1", "الدوري الفرنسي"),
    ("2025-26", "nl.1", "الدوري الهولندي"),
    ("2025-26", "pt.1", "الدوري البرتغالي"),
    ("2025-26", "tr.1", "الدوري التركي"),
    ("2026-27", "en.1", "الدوري الإنجليزي"),
    ("2026-27", "es.1", "الدوري الإسباني"),
    ("2026-27", "de.1", "الدوري الألماني"),
    ("2026-27", "it.1", "الدوري الإيطالي"),
    ("2026-27", "fr.1", "الدوري الفرنسي"),
]

ARAB_COUNTRIES = [
    ("Egypt", "مصر"), ("Saudi-Arabia", "السعودية"), ("United-Arab-Emirates", "الإمارات"),
    ("Qatar", "قطر"), ("Morocco", "المغرب"), ("Algeria", "الجزائر"),
    ("Tunisia", "تونس"), ("Jordan", "الأردن"), ("Kuwait", "الكويت"),
    ("Iraq", "العراق"), ("Bahrain", "البحرين"), ("Oman", "عُمان"),
    ("Lebanon", "لبنان"), ("Syria", "سوريا"),
]
API = "https://v3.football.api-sports.io"


_last = [0.0]


def _rate(min_gap=6.5):
    """API-Football المجاني: 10 طلبات/دقيقة — ننتظر بين الطلبات."""
    gap = time.time() - _last[0]
    if gap < min_gap:
        time.sleep(min_gap - gap)
    _last[0] = time.time()


def http_json(url, headers=None, timeout=25, retries=3, gap=6.5):
    for attempt in range(retries):
        if headers and "x-apisports-key" in headers:
            _rate(gap)
        try:
            req = urllib.request.Request(url, headers=headers or {"User-Agent": "LiveSat/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                time.sleep(12 * (attempt + 1))
                continue
            raise
    return {}


def europe(today, horizon, out, seen):
    for season, code, ar in LEAGUES:
        try:
            d = http_json(OPEN_BASE + season + "/" + code + ".json")
        except Exception as e:
            print("skip", season, code, str(e)[:50]); continue
        for m in d.get("matches", []):
            ds = m.get("date") or ""
            try:
                dt = datetime.date.fromisoformat(ds)
            except Exception:
                continue
            if dt < today or dt > horizon:
                continue
            key = (ds, m.get("team1"), m.get("team2"))
            if key in seen:
                continue
            seen.add(key)
            sc = (m.get("score") or {}).get("ft")
            out.append({
                "date": ds, "time": m.get("time") or "",
                "home": m.get("team1") or "", "away": m.get("team2") or "",
                "league": ar, "country": "", "round": m.get("round") or "",
                "score": ("%s-%s" % (sc[0], sc[1])) if sc else "",
                "status": "finished" if sc else "upcoming",
            })


def arab(today, horizon, out, seen):
    key = os.environ.get("APIFOOTBALL_KEY", "").strip()
    if not key:
        print("APIFOOTBALL_KEY غير موجود — تم تخطي الدوريات العربية")
        return
    H = {"x-apisports-key": key, "User-Agent": "LiveSat/1.0"}
    season = today.year if today.month > 6 else today.year - 1
    for country, ar in ARAB_COUNTRIES:
        try:
            lg = http_json(API + "/leagues?country=" + urllib.parse.quote(country), H)
            if lg.get("errors"):
                print("api errors", country, str(lg.get("errors"))[:120])
            ids = []
            for item in (lg.get("response") or [])[:1]:
                lid = item.get("league", {}).get("id")
                name = item.get("league", {}).get("name", "")
                if lid:
                    ids.append((lid, name))
            for lid, name in ids:
                fx = {}
                for try_season in (season, season - 1, season + 1):
                    fx = http_json(API + "/fixtures?league=%d&season=%d&next=10" % (lid, try_season), H)
                    if fx.get("response"):
                        break
                    if fx.get("errors"):
                        print("fixtures errors", country, lid, try_season, str(fx.get("errors"))[:120])
                for f in (fx.get("response") or []):
                    fi = f.get("fixture", {}) or {}
                    tm = f.get("teams", {}) or {}
                    gl = f.get("goals", {}) or {}
                    lg2 = f.get("league", {}) or {}
                    ds = str(fi.get("date", ""))[:10]
                    hh = str(fi.get("date", ""))[11:16]
                    k = (ds, (tm.get("home") or {}).get("name"), (tm.get("away") or {}).get("name"))
                    if k in seen:
                        continue
                    seen.add(k)
                    score = ""
                    if gl.get("home") is not None and gl.get("away") is not None:
                        score = "%s-%s" % (gl.get("home"), gl.get("away"))
                    out.append({
                        "date": ds, "time": hh,
                        "home": (tm.get("home") or {}).get("name") or "",
                        "away": (tm.get("away") or {}).get("name") or "",
                        "league": lg2.get("name") or name,
                        "country": ar, "round": str(lg2.get("round") or ""),
                        "score": score,
                        "status": "finished" if score else "upcoming",
                    })
        except Exception as e:
            print("arab skip", country, str(e)[:60])


def main():
    today = datetime.date.today()
    horizon = today + datetime.timedelta(days=10)
    out, seen = [], set()
    europe(today, horizon, out, seen)
    arab(today, horizon, out, seen)
    out.sort(key=lambda x: (x["date"], x["time"]))
    data = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(out),
        "matches": out[:500],
    }
    with open("matches.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    ar_count = len([m for m in out if m.get("country")])
    print("matches:", len(out), "| عربية:", ar_count, "| today:", today)


if __name__ == "__main__":
    main()
