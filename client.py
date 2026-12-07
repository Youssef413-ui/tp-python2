import socket
import threading

HOST = '127.0.0.1'
PORT = 5050

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

# Fonction qui écoute en continu les messages venant du serveur
def recevoir_messages():
    while True:
        try:
            message = client.recv(1024).decode('utf-8')
            if not message:
                break
            print(message)
        except:
            print("Connexion au serveur perdue.")
            client.close()
            break

# On lance l'écoute en arrière-plan
thread_reception = threading.Thread(target=recevoir_messages)
thread_reception.daemon = True
thread_reception.start()

# Boucle principale pour envoyer ses propres messages
while True:
    try:
        message = input()
        client.send(message.encode('utf-8'))
    except:
        break
