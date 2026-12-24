# -*- coding: utf-8 -*-
"""The spots' pages' data (tools/site/picos.json), out of the data repo (surf-dawn-data, public), so the site builds
without it:

    git -C ~/surf-dawn-data fetch
    python3 tools/picos_data.py ~/surf-dawn-data
    python3 tools/site_gen.py

Run it again when the spots or what is normal change there (a new zone, spots moved, normals/normals.json published
again): it reads the data repo's origin/main, never its working copy.

- spots/idx.json and spots/idx/<continent>.json: the continents, countries and zones, their names in Spanish and
  English and the Portuguese ones that differ (Tr.name in the apps: Portuguese, else Spanish).
- spots/r/<zone>.json: each spot's name, position and facing, and its swell window (the zone's "sw") where it has one.
- camaras/camaras.json: the live cams (the phones' Cámara en vivo), each [spot, owner, address], for camaras.html.
- videos/videos.json: the spots' films on YouTube (the phones' ▶), each [spot, who made it, YouTube id, address], played on
  the spot's page.
- normals/normals.json: each zone's «lo normal» (Cómo viene on the phones): the days it gives each month (the median
  of the years), the water and the morning's air (each month's median), and the years they come from.
- normals/spots.json: the same days, of each spot that only works with a big sea (the zone's "mn", kJ) on its own.

The apps' drift guard (tools/parity.py picos, in surf-dawn) runs snapshot() of this file as origin/main has it against
the data repo's origin/main and warns when picos.json is behind: spots added, moved or gone, or what is normal changed."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site", "picos.json")


def snapshot(show):
    """picos.json but for "data", with show(path) the data repo's file, parsed."""
    idx = show("spots/idx.json")
    normals, own = show("normals/normals.json"), show("normals/spots.json")
    continents, countries, regions = [], {}, {}
    for code, es, en, _ in idx["c"]:
        continents.append([code, es, en, idx.get("pt", {}).get(code, es)])
        part = show("spots/idx/%s.json" % code)
        pt = part.get("pt", {})
        for c, ces, cen in part["c"]:
            countries[c] = [ces, cen, pt.get(c, ces), code]
        for r in part["r"]:
            rid, country, res, ren = r[:4]
            zone = show("spots/r/%s.json" % rid)
            sw = zone.get("sw") or [None] * len(zone["s"])
            n = normals.get(rid)
            regions[rid] = {
                "c": country, "n": [res, ren, pt.get(rid, res)],
                # name, lat, lon, facing, the swell window (the facing where it has none)
                "s": [[s[0], s[1], s[2], s[3], sw[i] if sw[i] is not None else s[3]] for i, s in enumerate(zone["s"])],
                "m": [m[1] for m in n["m"]] if n else None,
                "tw": [m[1] for m in n["tw"]] if n else None,
                "tn": [m[1] for m in n["tn"]] if n else None,
                "y": n.get("y") if n else None, "yw": n.get("yw") if n else None,
            }
            if zone.get("mn"):
                regions[rid]["mn"] = zone["mn"]
                regions[rid]["own"] = {s: [m[1] for m in own[rid + "/" + s]] for s in zone["mn"] if rid + "/" + s in own}
    cams = [[c["spot"], c["name"], c["url"]] for c in show("camaras/camaras.json")]
    videos = [[v["spot"], v["name"], v["youtube"], v["url"]] for v in show("videos/videos.json")]
    return {"continents": continents, "countries": countries, "regions": regions, "cams": cams, "videos": videos}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = os.path.expanduser(sys.argv[1])

    def show(path):
        return json.loads(subprocess.check_output(["git", "-C", data, "show", "origin/main:" + path]))
    head = subprocess.check_output(["git", "-C", data, "rev-parse", "--short=8", "origin/main"]).decode().strip()
    out = dict(data=head, **snapshot(show))
    regions = out["regions"]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("%d zones, %d spots, %d cams, %d videos (surf-dawn-data %s) → %s"
          % (len(regions), sum(len(r["s"]) for r in regions.values()), len(out["cams"]), len(out["videos"]), head, os.path.relpath(OUT)))


if __name__ == "__main__":
    main()
