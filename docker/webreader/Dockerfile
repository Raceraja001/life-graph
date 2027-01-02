# Blood Browser box for services/web_reader.py (LIFE_GRAPH_WEB_READER=blood).
# context-dot-dev/blood-browser v0.1.14, MIT. Release file SHA-256 checked at build.
# Build: docker build -t lg-webreader:0.1.14 docker/webreader
FROM debian:bookworm-slim
ADD --checksum=sha256:415e7da0b603b87ada0b6d73ee000b3125f3924b2be27360ba12cc6a5bdd13cd \
    https://github.com/context-dot-dev/blood-browser/releases/download/v0.1.14/blood-browser-linux-x64.gz /tmp/bb.gz
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates >/dev/null \
 && rm -rf /var/lib/apt/lists/* \
 && gunzip -c /tmp/bb.gz > /usr/local/bin/blood-browser && chmod 755 /usr/local/bin/blood-browser && rm /tmp/bb.gz \
 && useradd -m reader
USER reader
ENTRYPOINT ["/usr/local/bin/blood-browser"]
