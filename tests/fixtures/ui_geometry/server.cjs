// Static server for the ui_geometry fixture apps: `node server.cjs <dir> <port>`.
"use strict";
const http = require("http");
const fs = require("fs");
const path = require("path");
const root = path.resolve(__dirname, process.argv[2] || "bad");
const port = Number(process.argv[3] || 4321);
http
  .createServer((req, res) => {
    const name = req.url === "/" ? "index.html" : path.basename(req.url.split("?")[0]);
    fs.readFile(path.join(root, name), (err, body) => {
      if (err) {
        res.writeHead(404);
        res.end("not found");
        return;
      }
      res.writeHead(200, { "content-type": name.endsWith(".css") ? "text/css" : "text/html" });
      res.end(body);
    });
  })
  .listen(port, "127.0.0.1");
