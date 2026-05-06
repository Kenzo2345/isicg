import socket
import json
import os
import threading
from flask import Flask, render_template, request

app = Flask(__name__)

CONFIG_FICH = "config.json"
CACHE_DIR = "cache/"

# initiali des fichier de config et cache
if not os.path.exists(CONFIG_FICH):
    with open(CONFIG_FICH, "w") as f:
        json.dump({"block_motcle": [], "block_extension": [".mp4"]}, f)

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

with open(CONFIG_FICH, "r") as f:
    config = json.load(f)

# sauvegarde
def save_config():
    with open(CONFIG_FICH, "w") as f:
        json.dump(config, f)

# configu Web
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        motcle = request.form.get("motcle")
        if motcle and motcle not in config["block_motcle"]:
            config["block_motcle"].append(motcle)
            save_config()
    return render_template("index.html", config=config)

def start_flask():
    app.run(port=5000)

# fct principale du proxy
def start_proxy():
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    proxy_socket.bind(("0.0.0.0", 8080))
    proxy_socket.listen(5)
    print("Proxy en ecoute sur le port 8080...")

    while True:
        client_socket, client_address = proxy_socket.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket,))
        thread.start()

#gere connex client
def handle_client(client_socket):
    try:
        request = client_socket.recv(4096).decode()
        print(f"Requete recue :\n{request}")

        #gere connex HTTPS
        if request.startswith("CONNECT"):
            handle_https_tunnel(client_socket, request)
            return

        #analyse la reqete pour extraire l'hote cible
        target_host, target_port = parse_request(request)

        if target_host is None:
            client_socket.close()
            return

        # bloque contenus interdits
        if is_blocked(request):
            client_socket.send(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            client_socket.close()
            return

        # verifie si reponse est dans cache
        cache_file = os.path.join(CACHE_DIR, f"{target_host.replace(':', '_')}.cache")
        if os.path.exists(cache_file):
            with open(cache_file, "rb") as f:
                cached_response = f.read()
                client_socket.send(cached_response)
                client_socket.close()
                return

        # connecter au serveur cible
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.connect((target_host, target_port))

        #converti la requete en HTTP/1.0
        cleaned_request = clean_request(request)
        server_socket.send(cleaned_request.encode())

        # Recevoir la reponse et la relayer au client
        response_data = b""
        while True:
            response = server_socket.recv(4096)
            if len(response) > 0:
                response_data += response
                if b"Content-Type: text/html" in response:
                    response = modify_html(response)
                client_socket.send(response)
            else:
                break

        # sauvegarde la reponse dans cache
        with open(cache_file, "wb") as f:
            f.write(response_data)

    except Exception as e:
        print(f"Erreur : {e}")
    finally:
        client_socket.close()

# gere les connexions HTTPS via CONNECT
def handle_https_tunnel(client_socket, request):
    try:
        target_host, target_port = parse_request(request)
        if target_host is None:
            client_socket.close()
            return

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.connect((target_host, target_port))

        client_socket.send(b"HTTP/1.1 200 Connection Established\r\n\r\n")

        # transfere donnes entre client et serveur
        client_thread = threading.Thread(target=forward_traffic, args=(client_socket, server_socket))
        server_thread = threading.Thread(target=forward_traffic, args=(server_socket, client_socket))
        client_thread.start()
        server_thread.start()
        client_thread.join()
        server_thread.join()

    except Exception as e:
        print(f"Erreur dans le tunnel HTTPS : {e}")
    finally:
        client_socket.close()

def forward_traffic(source, destination):
    try:
        while True:
            data = source.recv(4096)
            if len(data) > 0:
                destination.send(data)
            else:
                break
    except:
        pass
    finally:
        source.close()
        destination.close()

# nettoyer requete HTTP
def clean_request(request):
    lines = request.split("\r\n")
    cleaned = []
    for line in lines:
        if not line.startswith(("Connection:", "Proxy-Connection:", "Accept-Encoding:")):
            if line.startswith("HTTP/1.1"):
                line = line.replace("HTTP/1.1", "HTTP/1.0")
            cleaned.append(line)
    return "\r\n".join(cleaned)

def is_blocked(request):
    for motcle in config["block_motcle"]:
        if motcle in request:
            print(f"Requete bloque : contient le motcle '{motcle}'.")
            return True
    for ext in config["block_extension"]:
        if request.endswith(ext):
            print(f"Requete bloque : extension '{ext}' interdite.")
            return True
    return False

# modifi reponses HTML
def modify_html(response):
    try:
        html = response.decode("utf-8")
        html = html.replace("<title>", "<title>[Modifie par le Proxy] ")
        return html.encode("utf-8")
    except:
        return response

# extraire l'hote et le port depuis la requête
def parse_request(request):
    lines = request.split("\r\n")
    for line in lines:
        if line.startswith("Host:"):
            host = line.split(" ")[1]
            if ":" in host:
                return host.split(":")[0], int(host.split(":")[1])
            return host, 80
    return None, None

if __name__ == "__main__":
    flask_thread = threading.Thread(target=start_flask)
    flask_thread.start()
    start_proxy()