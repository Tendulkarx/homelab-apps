"""Keep Guest Wi-Fi devices off the Homelable map: every 10 minutes, hide any device waiting in
Inventory whose UniFi network is Guest (VLAN 40). Hidden devices stay listed under Hidden in
Inventory, where one can be restored. Runs as the `guest-filter` service, on Homelable's own image,
with the MCP service key (MCP_SERVICE_KEY in .env); talks to the backend on the stack network."""
import os
import time

import httpx

API = "http://backend:8000/api/v1/scan"
HEADERS = {"X-MCP-Service-Key": os.environ["MCP_SERVICE_KEY"]}
NETWORKS = {"Guest"}
EVERY = 600


def guest(device):
    props = {p.get("key"): p.get("value") for p in device.get("properties") or []}
    return device.get("status") == "pending" and props.get("Network") in NETWORKS


while True:
    try:
        pending = httpx.get(f"{API}/pending", headers=HEADERS, timeout=30).raise_for_status().json()
        ids = [d["id"] for d in pending if guest(d)]
        if ids:
            httpx.post(f"{API}/pending/bulk-hide", headers=HEADERS, json={"device_ids": ids}, timeout=30).raise_for_status()
            print(f"hid {len(ids)} guest device(s): " + ", ".join(d.get("hostname") or d["ip"] for d in pending if d["id"] in ids), flush=True)
    except Exception as exc:  # the backend starting or restarting, say: try again in a minute
        print(f"guest filter: {exc}", flush=True)
        time.sleep(60)
        continue
    time.sleep(EVERY)
