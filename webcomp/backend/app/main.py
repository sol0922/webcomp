from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(__file__))
from routers.students import register_student, authenticate_student, list_students


FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
MIME_TYPES = {
    ".html": "text/html",
    ".css": "text/css",
    ".js": "application/javascript",
    ".json": "application/json",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
}


def send_json(handler, status_code, payload):
    response_body = json.dumps(payload).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(response_body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type")
    handler.end_headers()
    handler.wfile.write(response_body)


def send_file(handler, file_path):
    try:
        with open(file_path, "rb") as f:
            content = f.read()
    except OSError:
        send_json(handler, 404, {"detail": "File not found."})
        return

    ext = os.path.splitext(file_path)[1].lower()
    content_type = MIME_TYPES.get(ext, "application/octet-stream")
    handler.send_response(200)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(content)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type")
    handler.end_headers()
    handler.wfile.write(content)


def resolve_static_path(path):
    path = urlparse(path).path
    if path == "/":
        path = "/home.html"

    requested_path = os.path.normpath(path.lstrip("/"))
    if requested_path.startswith(".."):
        return None

    full_path = os.path.join(FRONTEND_DIR, requested_path)
    if os.path.commonpath([FRONTEND_DIR, full_path]) != FRONTEND_DIR:
        return None

    return full_path


class StudentSignupHandler(BaseHTTPRequestHandler):
    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.log_message("Handling %s %s", self.command, self.path)
        self.send_response(204)
        self.send_cors_headers()
        self.end_headers()

    def do_HEAD(self):
        self.log_message("Handling %s %s", self.command, self.path)
        clean_path = urlparse(self.path).path
        if clean_path in ["/", "/home.html", "/login.html", "/course.html", "/api/students/list", "/api/students/register", "/api/students/login"]:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_cors_headers()
            self.end_headers()
            return

        static_path = resolve_static_path(self.path)
        if static_path and os.path.isfile(static_path):
            try:
                with open(static_path, "rb") as f:
                    content = f.read()
            except OSError:
                self.send_response(404)
                self.send_cors_headers()
                self.end_headers()
                return

            ext = os.path.splitext(static_path)[1].lower()
            content_type = MIME_TYPES.get(ext, "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_cors_headers()
            self.end_headers()
            return

        self.send_response(404)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        self.log_message("Handling %s %s", self.command, self.path)
        clean_path = urlparse(self.path).path
        if clean_path == "/api/students/list":
            students = list_students()
            send_json(self, 200, {"students": students})
            return

        if clean_path == "/api/students/register":
            send_json(self, 200, {"detail": "Use POST to submit registration to this endpoint."})
            return

        if clean_path == "/api/students/login":
            send_json(self, 200, {"detail": "Use POST to login with your student email."})
            return

        static_path = resolve_static_path(self.path)
        if static_path and os.path.isfile(static_path):
            send_file(self, static_path)
            return

        send_json(self, 404, {"detail": "Not found."})

    def do_POST(self):
        self.log_message("Handling %s %s", self.command, self.path)
        if self.path not in ["/api/students/register", "/api/students/login"]:
            send_json(self, 404, {"detail": "Not found."})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)

        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError:
            send_json(self, 400, {"detail": "Invalid JSON."})
            return

        if self.path == "/api/students/register":
            new_student, error = register_student(data)
            if error:
                send_json(self, 400, {"detail": error})
                return

            print(f"Current Registrations: {new_student}")
            send_json(
                self,
                200,
                {
                    "message": f"{new_student['name']} successfully enrolled in {new_student['enrolled_course']}!"
                },
            )
            return

        if self.path == "/api/students/login":
            student, error = authenticate_student(data)
            if error:
                send_json(self, 400, {"detail": error})
                return

            send_json(
                self,
                200,
                {
                    "message": f"Welcome back, {student['name']}!",
                    "student": student,
                },
            )
            return

        send_json(self, 404, {"detail": "Not found."})

    def handle_unknown(self):
        self.log_message("Unsupported method %s %s", self.command, self.path)
        send_json(self, 404, {"detail": "Not found."})

    def do_PUT(self):
        self.handle_unknown()

    def do_DELETE(self):
        self.handle_unknown()

    def do_PATCH(self):
        self.handle_unknown()


if __name__ == "__main__":
    server_address = ("127.0.0.1", 8000)
    print(f"Starting server at http://{server_address[0]}:{server_address[1]}")
    httpd = HTTPServer(server_address, StudentSignupHandler)
    httpd.serve_forever()
