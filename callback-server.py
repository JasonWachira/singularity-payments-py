from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        print("Callback received:", body.decode())

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        self.wfile.write(json.dumps({
            "ResultCode": 0,
            "ResultDesc": "Accepted"
        }).encode())

server = HTTPServer(("0.0.0.0", 8000), Handler)
print("Listening on http://localhost:8000")
server.serve_forever()
