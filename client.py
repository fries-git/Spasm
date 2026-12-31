import socket
import threading
import random
import os
import dotenv

dotenv.load_dotenv()

# Connecting To Server
def connect(ip="127.0.0.1", port=5500, mode="IPV4"):
    # Does this work? Who the fuck knows!
    if mode == "IPV4":
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((ip, port))
    elif mode == "IPV6":
        client = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        client.connect((ip, port))
    else:
        return("Invalid Mode passed.")

    return client

def receive():
    while True:
        try:
            # Receive Message From Server
            # If 'NAME'
            message = client.recv(1024).decode('utf-8')
            if message == 'NAME':
                client.send(f"NAME|{nickname}".encode('utf-8'))
            elif message == 'OCCUPIEDNAME':
                client.send(f"NAME|{nickname}{random.randint(1111,9999)}".encode('utf-8'))
            elif message.startswith("WHO|"):
                names = message.split("|", 1)[1].split(",")
                print(f"Online users:{", ".join(names)}")
            elif message == "CONNECTED":
                client.send("MOTD".encode('utf-8'))
            else:
                print(message)
        except:
            # Close Connection When Error
            print("An error occured")
            client.close()
            break
        
# Sending Messages To Server
def write():
    while True:
        message = '{}: {}'.format(nickname, input(''))
        if message == f"{nickname}: /WHO":
            client.send(f"WHO".encode('utf-8'))
        elif message == f"{nickname}: /AFK" or message == f"{nickname}: /AWAY":
            client.send(f"AWAY".encode('utf-8'))
        elif message == f"{nickname}: /BACK" or message == f"{nickname}: /RETURN":
            client.send(f"BACK".encode('utf-8'))
        elif message == f"{nickname}: /CLS" or message == f"{nickname}: /CLEAR":
            os.system('cls' if os.name == 'nt' else 'clear')
        else:
            client.send(f"MESSAGE|{message}".encode('utf-8'))

nickname = input("Choose your name for the chat: ")
client = connect("127.0.0.1")

receive_thread = threading.Thread(target=receive)
receive_thread.start()

write_thread = threading.Thread(target=write)
write_thread.start()    