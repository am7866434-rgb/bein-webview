# -*- coding: utf-8 -*-
"""
مباريات كرة القدم -> matches.json
  ١) PitchAPI  (PITCHAPI_KEY)  — يشمل الدوريات العربية والموسم الحالي
  ٢) openfootball (بدون مفتاح) — احتياطي للدوريات الأوروبية
"""
import json, os, time, urllib.request, urllib.error, urllib.parse, datetime

PITCH = "https://api.pitchapi.dev"
OPEN = "https://raw.githubusercontent.com/openfootball/football.json/master/"
EURO = [
    ("2025-26", "en.1", "الدوري الإنجليزي"), ("2025-26", "es.1", "الدوري الإسباني"),
    ("2025-26", "de.1", "الدوري الألماني"), ("2025-26", "it.1", "الدوري الإيطالي"),
    ("2025-26", "fr.1", "الدوري الفرنسي"), ("2025-26", "nl.1", "الدوري الهولندي"),
    ("2025-26", "pt.1", "الدوري البرتغالي"), ("2025-26", "tr.1", "الدوري التركي"),
    ("2026-27", "en.1", "الدوري الإنجليزي"), ("2026-27", "es.1", "الدوري الإسباني"),
    ("2026-27", "de.1", "الدوري الألماني"), ("2026-27", "it.1", "الدوري الإيطالي"),
    ("2026-27", "fr.1", "الدوري الفرنسي"),
]
ARAB_WORDS = ["egypt", "saudi", "emirat", "uae", "qatar", "morocco", "algeria", "tunisia",
              "jordan", "kuwait", "iraq", "bahrain", "oman", "lebanon", "syria", "arab",
              "مصر", "السعودية", "الإمارات", "قطر", "المغرب", "الجزائر", "تونس", "الأردن",
              "الكويت", "العراق", "البحرين", "عمان", "لبنان", "سوريا", "عربي"]
_last = [0.0]


def gap(sec=0.4):
    d = time.time() - _last[0]
    if d < sec:
        time.sleep(sec - d)
    _last[0] = time.time()


def get_json(url, headers=None, retries=3):
    for i in range(retries):
        gap()
        try:
            req = urllib.request.Request(url, headers=headers or {"User-Agent": "LiveSat/1.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < retries - 1:
                time.sleep(5 * (i + 1))
                continue
            raise
    return {}


def pick(d, *names, default=""):
    for n in names:
        if isinstance(d, dict) and d.get(n) not in (None, ""):
            return d.get(n)
    return default


def norm_match(m, fallback_date=""):
    """يحوّل أي شكل رد إلى صيغة موحّدة."""
    home = m.get("home_team") or m.get("homeTeam") or m.get("home") or {}
    away = m.get("away_team") or m.get("awayTeam") or m.get("away") or {}
    lg = m.get("league") or {}
    if isinstance(home, dict):
        home = pick(home, "name", "short_name", "title")
    if isinstance(away, dict):
        away = pick(away, "name", "short_name", "title")
    if isinstance(lg, dict):
        country = pick(lg, "country", "country_name", "nation")
        league = pick(lg, "name", "title")
    else:
        country, league = "", str(lg)
    ts = str(pick(m, "date", "kickoff", "start_time", "utc_date", "datetime", "time"))
    date = ts[:10] if len(ts) >= 10 and ts[4] == "-" else fallback_date
    hhmm = ""
    if "T" in ts:
        hhmm = ts[11:16]
    elif pick(m, "time_utc"):
        hhmm = str(m.get("time_utc"))[:5]
    sh = m.get("score_home", m.get("home_score", m.get("goals_home")))
    sa = m.get("score_away", m.get("away_score", m.get("goals_away")))
    score = ""
    if sh is not None and sa is not None:
        score = "%s-%s" % (sh, sa)
    return {
        "date": date, "time": hhmm, "home": home, "away": away,
        "league": league, "country": country, "round": str(pick(m, "round", "matchday")),
        "score": score, "status": "finished" if score else "upcoming",
    }


def pitch(today, horizon, out, seen):
    key = os.environ.get("PITCHAPI_KEY", "").strip()
    if not key:
        print("PITCHAPI_KEY غير موجود — تخطي")
        return
    H = {"X-API-KEY": key, "User-Agent": "LiveSat/1.0"}
    d = today
    got = 0
    first = True
    while d <= horizon:
        ds = d.isoformat()
        r = None
        for url in (
            PITCH + "/v1/date/" + ds + "?status=all",
            PITCH + "/v1/date/" + ds,
            PITCH + "/v1/matches?date=" + ds,
        ):
            try:
                r = get_json(url, H)
                break
            except Exception as e:
                print("pitch skip", ds, url.split("/v1/")[-1], str(e)[:70])
                r = None
        if first and r is not None:
            print("pitch raw:", json.dumps(r, ensure_ascii=False)[:400])
            first = False
        if not r:
            d += datetime.timedelta(days=1)
            continue
        if r.get("error"):
            print("pitch error", ds, str(r.get("error"))[:150])
        data = r.get("data")
        ms = []
        if isinstance(data, list):
            ms = data
        elif isinstance(data, dict):
            for k in ("matches", "fixtures", "events", "results"):
                if isinstance(data.get(k), list):
                    ms = data[k]
                    break
            if not ms:
                for v in data.values():
                    if isinstance(v, list) and v and isinstance(v[0], dict):
                        ms = v
                        break
        for m in (ms or []):
            nm = norm_match(m, ds)
            if not nm["home"] or not nm["date"]:
                continue
            k = (nm["date"], nm["home"], nm["away"])
            if k in seen:
                continue
            seen.add(k)
            out.append(nm)
            got += 1
        d += datetime.timedelta(days=1)
    print("pitch matches:", got)


def euro(today, horizon, out, seen):
    for season, code, ar in EURO:
        try:
            d = get_json(OPEN + season + "/" + code + ".json", {"User-Agent": "LiveSat/1.0"})
        except Exception as e:
            print("skip", season, code, str(e)[:50])
            continue
        for m in d.get("matches", []):
            ds = m.get("date") or ""
            try:
                dt = datetime.date.fromisoformat(ds)
            except Exception:
                continue
            if dt < today or dt > horizon:
                continue
            k = (ds, m.get("team1"), m.get("team2"))
            if k in seen:
                continue
            seen.add(k)
            sc = (m.get("score") or {}).get("ft")
            out.append({
                "date": ds, "time": m.get("time") or "",
                "home": m.get("team1") or "", "away": m.get("team2") or "",
                "league": ar, "country": "", "round": m.get("round") or "",
                "score": ("%s-%s" % (sc[0], sc[1])) if sc else "",
                "status": "finished" if sc else "upcoming",
            })


def main():
    today = datetime.date.today()
    horizon = today + datetime.timedelta(days=10)
    out, seen = [], set()
    pitch(today, horizon, out, seen)
    euro(today, horizon, out, seen)

    def is_arab(m):
        t = (str(m.get("country", "")) + " " + str(m.get("league", ""))).lower()
        return any(w in t for w in ARAB_WORDS)

    out.sort(key=lambda x: (x["date"], x["time"]))
    data = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(out),
        "arab": len([m for m in out if is_arab(m)]),
        "matches": out[:600],
    }
    with open("matches.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("matches:", len(out), "| عربية:", data["arab"], "| today:", today)


if __name__ == "__main__":
    main()
