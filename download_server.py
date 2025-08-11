import http.server
import socketserver
import os
import threading
import time

class FileDownloadHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/download':
            self.send_response(200)
            self.send_header('Content-Type', 'application/zip')
            self.send_header('Content-Disposition', 'attachment; filename="port_infrastructure_analyzer.zip"')
            self.end_headers()
            
            with open('port_infrastructure_analyzer.zip', 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Download Port Infrastructure Analyzer</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 50px; text-align: center; }
                    .download-btn { 
                        background-color: #4CAF50; color: white; padding: 15px 32px; 
                        text-align: center; text-decoration: none; display: inline-block; 
                        font-size: 16px; margin: 4px 2px; cursor: pointer; border-radius: 8px;
                    }
                </style>
            </head>
            <body>
                <h1>Port Infrastructure Analyzer</h1>
                <p>Click the button below to download your application:</p>
                <a href="/download" class="download-btn">Download ZIP File (22.8 KB)</a>
                <p><small>File includes all source code, LLM integration, and Bill of Quantities functionality</small></p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())

def start_download_server():
    PORT = 8000
    Handler = FileDownloadHandler
    
    with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Download server running at http://0.0.0.0:{PORT}")
        print("Access the download page in your browser")
        httpd.serve_forever()

if __name__ == "__main__":
    start_download_server()