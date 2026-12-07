
import socket
import threading
from datetime import datetime

HOST = "127.0.0.1"
PORT = 6000

# Conversation commune à tous les clients
conversation = []
verrou = threading.Lock()

# Création du serveur TCP
serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serveur.bind((HOST, PORT))
serveur.listen()

print(f"Serveur en écoute sur {HOST}:{PORT}")


def envoyer(client, texte):
    """Envoie une ligne de texte au client."""
    client.sendall((texte + "\n").encode("utf-8"))


def ajouter_conversation(message):
    """Ajoute un élément à la conversation commune."""
    with verrou:
        conversation.append(message)

    # Affichage dans le terminal du serveur
    print(message)


def gerer_client(client, adresse):
    nom = None

    # Lecture des lignes reçues du client
    flux = client.makefile("r", encoding="utf-8")

    try:
        # 1. Demander un pseudo
        while True:
            envoyer(client, "Choisissez un pseudo >")

            pseudo = flux.readline()

            if not pseudo:
                return

            pseudo = pseudo.strip()

            if pseudo:
                nom = pseudo
                break

            envoyer(client, "Pseudo invalide.")

        # 2. Accueil et arrivée
        envoyer(client, f"Bienvenue {nom} !")

        ajouter_conversation(
            f"*** {nom} s'est connecté(e)"
        )

        # 3. Menu principal
        while True:
            envoyer(
                client,
                "1 : écrire un message 2 : voir la conversation >"
            )

            choix = flux.readline()

            if not choix:
                break

            choix = choix.strip()

            # Choix 1 : écrire un message
            if choix == "1":

                envoyer(client, "Votre message >")

                message = flux.readline()

                if not message:
                    break

                # Supprimer les espaces et > à la fin
                message = message.rstrip("\r\n").rstrip("> ")

                if not message.strip():
                    envoyer(client, "Message vide.")
                    continue

                heure = datetime.now().strftime("%H:%M")

                ligne = f"[{heure}] {nom} : {message}"

                ajouter_conversation(ligne)

                envoyer(client, "Message envoyé.")

            # Choix 2 : afficher la conversation
            elif choix == "2":

                envoyer(client, "--- conversation ---")

                with verrou:
                    historique = conversation.copy()

                if historique:
                    for ligne in historique:
                        envoyer(client, ligne)
                else:
                    envoyer(client, "(vide)")

                envoyer(client, "--- fin ---")

            # Autre choix
            else:
                envoyer(client, "Choix invalide.")

    except (OSError, UnicodeError):
        pass

    finally:
        # 4. Déconnexion
        if nom is not None:
            ajouter_conversation(
                f"*** {nom} s'est déconnecté(e)"
            )

        flux.close()
        client.close()


# 5. Accepter plusieurs clients
while True:
    client, adresse = serveur.accept()

    thread = threading.Thread(
        target=gerer_client,
        args=(client, adresse)
    )

    thread.start()
