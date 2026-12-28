#!/usr/bin/env python3
# Lab 5 - HTTP Web Proxy Server
#
# Complete the TODO sections.
# Test after each milestone.

from socket import *
import os
import sys

if len(sys.argv) <= 1:
    print('Usage : "python ProxyServer.py server_ip"')
    sys.exit(2)

PORT = 8888
CACHE_DIR = "cache"

# ============================================================
# STEP 1 - Create the listening socket
# ============================================================

tcpSerSock = socket(AF_INET, SOCK_STREAM)

# TODO 1
# Allow quick restart of the proxy server
tcpSerSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

# TODO 2
# Bind the server socket to:
#   IP   = sys.argv[1]
#   PORT = 8888
tcpSerSock.bind((sys.argv[1], PORT))

# TODO 3
# Start listening for connections
tcpSerSock.listen(5)

print("Proxy server starting...")

# ============================================================
# Helper Function
# ============================================================

def cache_path(url):
    """
    Convert a URL into a safe filename.
    """

    safe = url.replace("/", "_")
    safe = safe.replace("?", "_")
    safe = safe.replace(":", "_")

    return os.path.join(CACHE_DIR, safe or "index")

# ============================================================
# Main Loop
# ============================================================

while True:

    print("Ready to serve...")

    tcpCliSock, addr = tcpSerSock.accept()

    print("Received a connection from:", addr)

    # ========================================================
    # STEP 2 - Receive Client Request
    # ========================================================

    # TODO 4
    # Receive request and decode UTF-8
    message = tcpCliSock.recv(4096).decode("utf-8", "ignore")

    if not message:
        tcpCliSock.close()
        continue

    print(message.split("\n")[0])

    # ========================================================
    # STEP 3 - Extract URL
    # ========================================================

    target = message.split()[1]

    if target.startswith("http://"):
        target = target[len("http://"):]

    target = target.lstrip("/")

    hostn = target.split("/")[0]

    if "/" in target:
        path = "/" + target.split("/", 1)[1]
    else:
        path = "/"

    # ========================================================
    # STEP 4 - Determine Host and Port
    # ========================================================

    host_only = hostn
    port = 80

    # TODO 5
    if ":" in hostn:
        host_only, port_str = hostn.split(":", 1)
        port = int(port_str)

    filetouse = cache_path(target)

    print(filetouse)

    try:

        # ====================================================
        # STEP 5 - Read From Cache
        # ====================================================

        # TODO 6
        # Open cached file in binary mode
        f = open(filetouse, "rb")

        # TODO 7
        # Read cached response
        outputdata = f.read()

        if f:
            f.close()

        # TODO 8
        # Send cached data back to client
        tcpCliSock.sendall(outputdata)

        print("Read from cache")

    except IOError:

        # ====================================================
        # STEP 6 - Create Connection To Origin Server
        # ====================================================

        # TODO 9
        # Create TCP socket
        c = socket(AF_INET, SOCK_STREAM)

        print(hostn)

        try:

            # TODO 10
            # Set timeout to 10 seconds
            c.settimeout(10)

            # TODO 11
            # Connect to:
            #   (host_only, port)
            c.connect((host_only, port))

            # =================================================
            # STEP 7 - Send HTTP GET Request
            # =================================================

            request = (
                "GET " + path + " HTTP/1.0\r\n"
                "Host: " + hostn + "\r\n"
                "Connection: close\r\n\r\n"
            )

            # TODO 12
            # Send request to the web server
            c.sendall(request.encode("utf-8"))

            # =================================================
            # STEP 8 - Receive Response
            # =================================================

            buffer = b""

            # TODO 13
            # Receive all data from origin server
            while True:
                data = c.recv(4096)
                if not data:
                    break
                buffer += data

            # =================================================
            # STEP 9 - Return Response To Client
            # =================================================

            # TODO 14
            # Send response to browser
            tcpCliSock.sendall(buffer)

            # =================================================
            # STEP 10 - Cache Successful Responses
            # =================================================

            status_line = buffer.split(b"\r\n", 1)[0]

            if b" 200 " in status_line:

                os.makedirs(CACHE_DIR, exist_ok=True)

                tmpFile = open(filetouse, "wb")

                # TODO 15
                # Save response into cache file
                tmpFile.write(buffer)

                tmpFile.close()

            else:

                print(
                    "Not cached:",
                    status_line.decode(
                        "utf-8",
                        "ignore"
                    )
                )

            if c:
                c.close()

        except Exception as e:

            print("Illegal request:", e)

            # =================================================
            # STEP 11 - Send Error Page
            # =================================================

            # TODO 16
            # Send back a simple
            # HTTP/1.0 404 Not Found page
            tcpCliSock.sendall(
                b"HTTP/1.0 404 Not Found\r\n"
                b"Content-Type: text/html\r\n\r\n"
                b"<html><body><h1>404 Not Found</h1>"
                b"<p>The proxy could not fetch that object.</p>"
                b"</body></html>"
            )
            
            if c:
                c.close()

    tcpCliSock.close()

tcpSerSock.close()