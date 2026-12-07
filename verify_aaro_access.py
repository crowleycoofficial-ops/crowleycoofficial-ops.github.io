import json, pathlib, datetime, urllib.robotparser
from playwright.sync_api import sync_playwright
entries=json.loads(pathlib.Path("data/aaro-access-check.json").read_text())
result={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"method":"ordinary Chromium browser, default UA, no proxy, one navigation per URL","documents":[]}
with sync_playwright() as p:
    browser=p.chromium.launch(channel="chrome",headless=True)
    ctx=browser.new_context(accept_downloads=False)
    page=ctx.new_page()
    ua=page.evaluate("navigator.userAgent")
    result["user_agent"]=ua
    try:
        robot_response=page.goto("https://www.aaro.mil/robots.txt",timeout=30000)
        result["robots_http"]=robot_response.status if robot_response else None
        robots=urllib.robotparser.RobotFileParser()
        if robot_response and robot_response.status==200:
            robots.parse(robot_response.text().splitlines())
            result["robots_checked"]=True
        else:
            result["robots_checked"]=False
        for e in entries:
            row={"id":e["id"],"url":e["url"]}
            if not result["robots_checked"] or not robots.can_fetch(ua,e["url"]):
                row["result"]="not-tested-robots-unavailable-or-disallowed"
                result["documents"].append(row);continue
            events=[]
            def collect(response):
                if response.request.is_navigation_request():
                    events.append({"url":response.url,"status":response.status,"content_type":response.headers.get("content-type",""),"server":response.headers.get("server","")})
            page.on("response",collect)
            try:
                page.goto(e["url"],wait_until="commit",timeout=30000)
            except Exception:
                pass
            finally:
                page.remove_listener("response",collect)
            row["responses"]=events
            row["result"]=("browser-accessible" if any(v["status"]==200 and "pdf" in v["content_type"].lower() for v in events)
                           else "blocked-external-cause-unconfirmed" if any(v["status"]==403 for v in events)
                           else "unresolved")
            result["documents"].append(row)
    finally:
        browser.close()
pathlib.Path("aaro-access-report.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
