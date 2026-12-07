
import socket

HOST = "127.0.0.1"
PORT = 6000

# Création du socket client
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    # Connexion au serveur
    client.connect((HOST, PORT))

    # Lecture des lignes envoyées par le serveur
    flux = client.makefile("r", encoding="utf-8")

    while True:
        ligne = flux.readline()

        # Le serveur a fermé la connexion
        if not ligne:
            break

        texte = ligne.rstrip("\r\n")

        # Si la ligne se termine par >,
        # le serveur attend une réponse
        if texte.endswith(">"):

            print(texte, end="", flush=True)

            try:
                reponse = input()
            except (EOFError, KeyboardInterrupt):
                break

            client.sendall(
                (reponse + "\n").encode("utf-8")
            )

        else:
            print(texte)

except ConnectionRefusedError:
    print("Connexion refusée : le serveur n'est pas lancé.")

except OSError as erreur:
    print(f"Erreur réseau : {erreur}")

finally:
    client.close()
    print("\nConnexion fermée.")
