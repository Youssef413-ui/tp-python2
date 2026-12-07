import socket
import threading

HOST = '127.0.0.1'  # Adresse locale (localhost)
PORT = 5050       # Port d'écoute

serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.bind((HOST, PORT))
serveur.listen()

clients = []

# Envoyer un message à tous les clients connectés (sauf l'expéditeur)
def diffuser(message, client_expediteur=None):
    for client in clients:
        if client != client_expediteur:
            try:
                client.send(message.encode('utf-8'))
            except:
                clients.remove(client)

# Gérer chaque client individuellement
def gerer_client(client):
    try:
        # 1. Le serveur demande le nom dès la connexion
        client.send("Quel est votre nom ? ".encode('utf-8'))
        nom = client.recv(1024).decode('utf-8').strip()
        
        print(f"[NOUVELLE CONNEXION] {nom} a rejoint le serveur.")
        diffuser(f"\n--- {nom} a rejoint le chat ---\n", client)

        # 2. Boucle de discussion
        while True:
            message = client.recv(1024).decode('utf-8')
            if not message:
                break
            texte_formate = f"{nom} : {message}"
            print(texte_formate) # Affiche sur la console du serveur
            diffuser(texte_formate, client) # Envoie à l'autre utilisateur

    except:
        pass
    finally:
        # Gestion de la déconnexion
        if client in clients:
            clients.remove(client)
        client.close()
        print(f"[DÉCONNEXION] {nom} est parti.")
        diffuser(f"\n--- {nom} a quitté le chat ---\n")

print(f"Serveur démarré sur {HOST}:{PORT}. En attente de connexions...")

# Boucle principale pour accepter les nouveaux clients
while True:
    client, adresse = serveur.accept()
    clients.append(client)
    # Lancement d'un thread (fil d'exécution) dédié pour ce client
    thread = threading.Thread(target=gerer_client, args=(client,))
    thread.start()
