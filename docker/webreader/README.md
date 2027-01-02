# Web reader box (Blood Browser)

Used by `life_graph/services/web_reader.py` when `LIFE_GRAPH_WEB_READER=blood`
(owner trial 2027-01-02 → 2027-01-16). Default is `plain`.

Each page runs in a throwaway container: read-only, non-root, no capabilities,
512 MB, no host folders, on the `lg-webreader` network. The firewall lets that
network reach the **public internet only**: this PC, the LAN, the tailnet
(100.64/10), Docker networks and link-local (cloud metadata) are dropped.
`safe_fetch.check_url` still refuses private URLs before the box starts.

Setup (once, as root where noted):

```sh
docker build -t lg-webreader:0.1.14 docker/webreader
docker network create --driver bridge --subnet 10.211.0.0/24 \
  -o com.docker.network.bridge.name=br-lg-web lg-webreader
sudo install -m 755 docker/webreader/lg-webreader-firewall /usr/local/sbin/
sudo install -m 644 docker/webreader/lg-webreader-firewall.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now lg-webreader-firewall
```

Switch on in `.env`: `LIFE_GRAPH_WEB_READER=blood` and
`LIFE_GRAPH_WEB_READER_LOG=<path>.jsonl` (one line per page: host, reader,
ok, ms, chars, fallback). Switch off: remove the line or set `plain`.
