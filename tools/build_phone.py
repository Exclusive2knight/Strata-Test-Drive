#!/usr/bin/env python3
"""Build the phone apps (src/phone/, from the Mission_Strata_Phone_Apps package) into two files the game loads in the phone screen:

  phone/ios.html      every app in the iOS style
  phone/android.html  every app in the Android style (with the Roboto font)

The game opens one of them in an iframe with ?app=<id> (messages, phone, mail, clock, calendar, weather, photos, music, settings, wallet...)
and connects it through window.MissionStrata.onAction / MissionStrataPhone.setState (see phone2* in src/app_template.html).
Scripts and styles are minified with esbuild (whitespace and syntax only: the apps use global names).
Run by build.py; standalone: python3 tools/build_phone.py
"""
import base64, json, os, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "src", "phone")
OUT = os.path.join(HERE, "phone")
ESBUILD = "/opt/npm-tools/node_modules/esbuild/bin/esbuild"
APPS = [("browser", "Safari", "Chrome"), ("northline", "Northline", "Northline"), ("wallet", "Wallet", "Wallet"), ("maps", "Maps", "Maps"),
        ("googlemaps", "Google Maps", "Google Maps"), ("waze", "Waze", "Waze"), ("music", "Music", "YouTube Music"), ("phone", "Phone", "Phone"),
        ("messages", "Messages", "Messages"), ("mail", "Mail", "Gmail"), ("weather", "Weather", "Weather"), ("clock", "Clock", "Clock"),
        ("calendar", "Calendar", "Calendar"), ("photos", "Photos", "Photos"), ("settings", "Settings", "Settings"), ("google", "Google", "Google"),
        ("store", "App Store", "Play Store"), ("stocks", "Stocks", "Stocks"), ("garage", "Garage", "Garage"), ("jobs", "Gig Jobs", "Gig Jobs"),
        ("auction", "Auction", "Auction"), ("lottery", "Lottery", "Lottery"), ("uber", "Uber", "Uber"), ("rental", "Rent-A-Car", "Rent-A-Car")]


def mini(code, loader):
    try:
        r = subprocess.run([ESBUILD, "--loader=" + loader, "--minify-whitespace", "--minify-syntax", "--target=es2020", "--legal-comments=none",
                            "--charset=utf8", "--log-level=error"], input=code, capture_output=True, text=True, check=True)
        return r.stdout
    except Exception as e:  # no esbuild: ship it as is
        print("build_phone: not minified:", e)
        return code


def main():
    rd = lambda f: open(os.path.join(SRC, f), encoding="utf-8").read()
    css = mini(rd("styles.css"), "css")
    js = mini("\n".join(rd(f) for f in ["core.js", "runtime.js", "apps.js", "events.js"]), "js")
    raw = open(os.path.join(SRC, "Roboto.woff2"), "rb").read()
    font = ("/* Roboto, SIL Open Font License 1.1 (src/phone/Roboto-LICENSE.txt) */@font-face{font-family:Roboto;src:url(data:font/woff2;base64,"
            + base64.b64encode(raw).decode() + ") format('woff2');font-weight:100 900;font-style:normal;font-display:swap}")
    os.makedirs(OUT, exist_ok=True)
    for os_, col in (("ios", 1), ("android", 2)):
        names = {a[0]: a[col] for a in APPS}
        cfg = {"id": "messages", "name": names["messages"], "os": os_, "names": names, "routes": {}}
        html = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                '<meta name="color-scheme" content="light dark"><title>Mission Strata phone</title><style>' + (font if os_ == "android" else "") + css +
                '</style></head><body><div id="root"></div><div id="toast" class="toast" role="status" aria-live="polite"></div><div id="modal"></div>'
                '<script>window.addEventListener("error",e=>window.__APP_ERROR=e.message);window.APP_CONFIG=' + json.dumps(cfg) +
                ';window.APP_ASSETS={};</script><script>' + js.replace("</script", "<\\/script") + "</script></body></html>")
        p = os.path.join(OUT, os_ + ".html")
        open(p, "w", encoding="utf-8").write(html)
        print("phone/%s.html %d KB" % (os_, len(html) // 1024))


if __name__ == "__main__":
    main()
