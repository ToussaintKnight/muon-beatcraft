#!/usr/bin/env python3
"""
伯图馆生命周期引擎 — muon-beatcraft Notion 知识保鲜自动化
每天凌晨执行一次，自动维护知识保鲜状态。

Rules:
  1. 保鲜状态: 最近自检>30天 → 需重审; >90天 → 已过期
  2. 新条目默认值: 状态=待处理, 保鲜状态=鲜活, 纯度P=0.3
  3. 引力W: 从旧版"相关性"字段继承
"""

import os, json, datetime, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError

TEST_DB = "36b69df5-1fe6-80b5-a4dc-000b82eb9cf3"

def get_key():
    env_path = os.path.expanduser("~/.hermes/.env")
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line.startswith("NOTION_API_KEY="):
                return line.split("=", 1)[1]
    return ""

NOTION_KEY = get_key()
HEADERS = {
    "Authorization": f"Bearer {NOTION_KEY}",
    "Notion-Version": "2025-09-03",
    "Content-Type": "application/json",
}

def api(method, path, data=None):
    url = f"https://api.notion.com/v1/{path}"
    body = json.dumps(data).encode() if data else None
    req = Request(url, data=body, headers=HEADERS, method=method)
    try:
        resp = urlopen(req, timeout=15)
        return json.loads(resp.read())
    except HTTPError as e:
        print(f"  ⚠️ {method} {path}: {e.code}")
        return None
    except Exception as e:
        print(f"  ⚠️ {method} {path}: {e}")
        return None

def main():
    today = datetime.date.today()
    updated = errors = skipped = 0
    
    result = api("POST", f"data_sources/{TEST_DB}/query", {
        "page_size": 100,
        "sorts": [{"property": "日期", "direction": "descending"}]
    })
    if not result or "results" not in result:
        print("ERROR: Cannot query database"); return
    
    entries = result["results"]
    print(f"📊 伯图馆保鲜引擎 — {today}")
    print(f"总条目: {len(entries)}\n")
    
    for entry in entries:
        props = entry["properties"]
        pid = entry["id"]
        title = (props.get("标题", {}).get("title", [{}])[0]
                 .get("text", {}).get("content", "无标题"))[:40]
        
        lc = props.get("最近自检", {}).get("date")
        fr = props.get("保鲜状态", {}).get("select")
        st = props.get("状态", {}).get("select")
        gw = props.get("引力 W", {}).get("number")
        pp = props.get("纯度 P", {}).get("number")
        cr = props.get("日期", {}).get("date")
        
        last_check = lc.get("start") if lc else None
        freshness = fr.get("name") if fr else None
        status = st.get("name") if st else None
        gravity = gw if gw is not None else None
        purity = pp if pp is not None else None
        created = cr.get("start") if cr else None
        
        updates = {}
        reasons = []
        
        # Rule 1: 保鲜状态
        ref = None
        if last_check:
            ref = datetime.date.fromisoformat(last_check)
        elif created:
            ref = datetime.date.fromisoformat(created)
        if ref:
            d = (today - ref).days
            if d > 90 and freshness != "已过期":
                updates["保鲜状态"] = {"select": {"name": "已过期"}}
                reasons.append(f"保鲜→过期({d}d)")
            elif d > 30 and freshness not in ("需重审", "已过期"):
                updates["保鲜状态"] = {"select": {"name": "需重审"}}
                reasons.append(f"保鲜→重审({d}d)")
        
        # Rule 2: 默认值
        if not freshness and not last_check:
            updates["保鲜状态"] = {"select": {"name": "鲜活"}}
            updates["最近自检"] = {"date": {"start": today.isoformat()}}
            reasons.append("新条目初始化")
        if not status:
            updates["状态"] = {"select": {"name": "待处理"}}
            reasons.append("状态初始化")
        if purity is None:
            updates["纯度 P"] = {"number": 0.3}
            reasons.append("纯度P初始化")
        if gravity is None:
            old = props.get("相关性", {}).get("number")
            updates["引力 W"] = {"number": old if old else 5}
            reasons.append(f"引力W={'相关性:'+str(old) if old else '5(默认)'}")
        
        if not updates:
            skipped += 1; continue
        
        r = api("PATCH", f"pages/{pid}", {"properties": updates})
        if r:
            updated += 1
            print(f"  ✅ {title}")
            for rr in reasons: print(f"     └ {rr}")
        else:
            errors += 1
            print(f"  ❌ {title}")
    
    print(f"\n{'='*40}")
    print(f"✅ {updated} | ⏭️ {skipped} | ❌ {errors}")

if __name__ == "__main__":
    main()
