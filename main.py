import socket
import json
import threading

host_ip = "127.0.0.1"
host_port = 8080
max_connections = 1


#function to generate the responses
def generateResponse(code, message, type, body):
    if type == "json":
        type = "application/json"
        body = json.dumps(body)
    else:
        type = "text/plain"
    response = (
        f"HTTP/1.1 {code} {message}\r\n"
        f"Content-Type: {type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        "\r\n"
        f"{body}"
    ).encode()
    return response

def handleClient(client, address):
    headers = {}
    #recieve the incomming data(in bytes)
    request = client.recv(4096).decode()

    #parsing the request and dividing into headers and body
    header_part, body = request.split("\r\n\r\n", 1)

    request_line = header_part.splitlines()[0]
    request_method, request_endpoint_url, http_version = request_line.split(" ", 2)
    request_endpoint = request_endpoint_url.split("?",1)[0]
    if request_endpoint != "/favicon.ico":
        print(f"{request_method} request from {address[0]} at {request_endpoint}")

    #header Parsing
    for line in header_part.splitlines()[1:]:
        key, value = line.split(":", 1)
        headers[key.strip()] = value.strip()

    #body Parsing
    body_bytes = body.encode()
    while int(headers.get("Content-Length", 0)) > len(body_bytes):
        body_bytes += client.recv(4096)
    body = body_bytes.decode()

    if request_endpoint == "/ping":
        client.sendall(generateResponse(200, "OK", "text", "pong"))
    elif request_endpoint == "/json":
        response = {"name": "Mithushanth","age": 20}
        client.sendall(generateResponse(200, "OK", "json", response))
    else:
        client.sendall(generateResponse(200, "OK", "text", f"You have reached out to {request_endpoint}"))

    client.close()

#creating the server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#this line so we can reuse the port even in waiting time immediately after closig the connection
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

#binding the ip and port for the server to listen on
server.bind((host_ip, host_port))

#listening for traffic 1 means how many can join the server before no more traffic is allowed
server.listen(max_connections)
print(f"Server Listening at: http://{host_ip}:{host_port}/")

while True:
    #get the client object and the (address)=>(ip, port)
    client, address = server.accept()
    threading.Thread(target=handleClient, args=(client, address)).start()