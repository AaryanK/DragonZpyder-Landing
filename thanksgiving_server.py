import os, io, json, urllib.request, urllib.parse, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import qrcode

REPO = "AaryanK/DragonZpyder"
SITE = "https://dragonzpyder.xyz/"
APP = SITE + "app"
RELEASES = "https://github.com/" + REPO + "/releases"
BUILDS = "https://github.com/" + REPO + "/actions"
CSS = """*{box-sizing:border-box}html{color-scheme:dark}body{margin:0;background:#180f15;color:#fff8e8;font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;min-height:100vh}main{min-height:100vh;min-height:100svh;display:grid;grid-template-columns:1.65fr 1fr;align-items:center;gap:5vw;padding:5vh 6vw;border:1.2vw solid #372121;background:radial-gradient(ellipse at 0% 0%,#44251d 0,transparent 54%),#180f15}.brand{font-weight:750;font-size:clamp(21px,2.2vw,50px);letter-spacing:.045em;display:flex;align-items:center;gap:14px}.mark{color:#f9be68;font-size:1.4em}.date{color:#e2b98a;font-size:clamp(14px,1.35vw,32px);font-weight:650;letter-spacing:.16em;text-transform:uppercase;margin:4vh 0 1vh}h1{font-family:Georgia,'Times New Roman',serif;font-weight:400;letter-spacing:-.045em;font-size:clamp(52px,7.6vw,180px);line-height:.94;margin:0 0 3vh}h1 em{font-weight:400;color:#ffc47f}p{font-size:clamp(19px,2.15vw,48px);line-height:1.38;margin:0;color:#e9d9cc}.sponsor{margin-top:3.5vh;padding-top:2.3vh;border-top:1px solid #755242;font-size:clamp(14px,1.4vw,32px);color:#e2b98a}.qr{background:#fff;color:#1c1515;padding:clamp(15px,2vw,46px);border-radius:22px;width:min(32vw,64vh);max-width:100%;margin:auto;text-align:center;box-shadow:0 10px 40px #0004}.qr img{display:block;width:100%;height:auto;image-rendering:pixelated}.qr h2{font-size:clamp(18px,2vw,44px);line-height:1.1;margin:0 0 4px}.qr p{font-size:clamp(12px,1.1vw,24px);color:#453b37}.links{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:2vh}.links a{color:#ffe2af;font-size:clamp(14px,1.35vw,30px);text-decoration:underline;text-underline-offset:4px}.guest{max-width:780px;margin:auto;padding:7vh 6vw;min-height:100vh}.guest h1{font-size:clamp(48px,9vw,92px);margin:5vh 0 2vh}.guest p{font-size:clamp(18px,3vw,24px);margin-bottom:25px}.button{display:block;background:#ffce8c;color:#241718;text-decoration:none;padding:20px 22px;border-radius:12px;font-weight:750;font-size:20px;margin:14px 0}.button.secondary{background:transparent;color:#ffce8c;border:1px solid #ffce8c}.small{font-size:15px!important;color:#e2b98a}.guest a:not(.button){color:#ffce8c}@media(max-aspect-ratio:1/1){main{grid-template-columns:1fr;gap:26px;padding:7vh 7vw}.qr{width:min(75vw,330px)}h1{font-size:clamp(58px,12vw,100px)}.date{margin-top:3vh}.links{margin:20px 0}}"""
def document(body):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><meta name='theme-color' content='#180f15'><title>Thanksgiving 2026 · DragonZpyder</title><style>"+CSS+"</style></head><body>"+body+"</body></html>").encode()
def public_apk():
    try:
        req=urllib.request.Request("https://api.github.com/repos/"+REPO+"/releases?per_page=10",headers={"User-Agent":"DragonZpyder-Thanksgiving","Accept":"application/vnd.github+json"})
        with urllib.request.urlopen(req,timeout=4) as response:
            releases=json.load(response)
        for release in releases:
            if release.get("draft"): continue
            for asset in release.get("assets",[]):
                url=asset.get("browser_download_url","")
                if asset.get("name","").lower().endswith(".apk") and url.startswith("https://github.com/"+REPO+"/releases/download/"):
                    return url
    except Exception:
        pass
    return None
class Handler(BaseHTTPRequestHandler):
    def send(self,content,kind="text/html; charset=utf-8",status=200):
        self.send_response(status); self.send_header("Content-Type",kind); self.send_header("Content-Length",str(len(content))); self.send_header("Cache-Control","no-store"); self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Referrer-Policy","no-referrer"); self.end_headers()
        if self.command!="HEAD": self.wfile.write(content)
    def redirect(self,url):
        self.send_response(302); self.send_header("Location",url); self.send_header("Cache-Control","no-store"); self.end_headers()
    def do_HEAD(self): self.do_GET()
    def do_GET(self):
        path=urllib.parse.urlsplit(self.path).path
        if path=="/healthz": return self.send(b"ok","text/plain")
        if path=="/qr.png":
            host=os.getenv("RAILWAY_PUBLIC_DOMAIN") or self.headers.get("Host","")
            if not re.fullmatch(r"[a-zA-Z0-9.-]+(?::[0-9]+)?",host): return self.send(b"Invalid host","text/plain",400)
            image=qrcode.make("https://"+host+"/welcome",error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=12,border=4)
            out=io.BytesIO(); image.save(out,format="PNG"); return self.send(out.getvalue(),"image/png")
        if path=="/download":
            url=public_apk()
            if url: return self.redirect(url)
            return self.send(document("<div class='guest'><div class='brand'>DragonZpyder</div><h1>Android beta</h1><p>A public APK download is not available from our release feed yet. You can view the project’s Android build history, or use DragonZpyder in your browser.</p><a class='button' href='"+APP+"'>Open web app</a><a class='button secondary' href='"+RELEASES+"'>Check public releases</a><a href='"+BUILDS+"'>Build history (GitHub sign-in may be required)</a><p class='small'>Only install APKs from a trusted official release.</p></div>"))
        if path=="/welcome":
            return self.send(document("<div class='guest'><div class='brand'><span class='mark'>✳</span> DragonZpyder</div><h1>Happy <em>Thanksgiving.</em></h1><p>Thank you for sharing a meal with us. Everyone is welcome at the table.</p><p>Meet DragonZpyder, a personal AI platform being built to connect intelligence, tools and everyday tasks.</p><a class='button' href='"+APP+"'>Open DragonZpyder on the web</a><a class='button secondary' href='/download'>Android APK & beta downloads</a><a href='"+SITE+"'>Learn more about DragonZpyder</a><p class='small'>The Android app is a development beta; availability and functionality may vary.</p></div>"))
        if path not in ("/","/display"): return self.send(b"Not found","text/plain",404)
        return self.send(document("<main><section><div class='brand'><span class='mark'>✳</span> DragonZpyder</div><div class='date'>November 26, 2026 · Thanksgiving</div><h1>Happy<br><em>Thanksgiving.</em></h1><p>Enjoy a turkey dinner on us.<br>Good food. Good company. Everyone welcome.</p><div class='sponsor'>Proudly sponsored by DragonZpyder</div></section><section><div class='qr'><img src='/qr.png' alt='Scan to visit DragonZpyder Thanksgiving welcome page'><h2>Scan to learn more</h2><p>Website & Android beta</p></div><div class='links'><a href='"+SITE+"'>dragonzpyder.xyz</a><a href='/download'>Android downloads</a></div></section></main>"))
ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","8080"))),Handler).serve_forever()
