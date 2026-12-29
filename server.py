import socket
import threading
from datetime import datetime

host = '127.0.0.1'
port = 5500

motd = "Welcome to Spasm! {year}/{month}/{day} - {hour}:{minute}:{second}"

clients = []
nicknames = []

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((host, port))
server.listen()

class Message:
    def __init__(self, raw):
        self.raw = raw
        self.parsedata()

    def parsedata(self):
        text = self.raw
        parts = text.split("|")
        self.command = parts[0]
        self.payload = parts[1:]

def broadcast(message, fromclient):
    print(message)
    for client in clients:
        if client != fromclient:
            client.send(message.encode('utf-8'))

def sendtonick(message, nickname):
    print(message)
    if nickname in nicknames:
        index = nicknames.index(nickname)
        client = clients[index]
        client.send(message.encode('utf-8'))

def sendtoclient(client, message):
    print(message)
    client.send(message.encode('utf-8'))

def clienttonick(client):
    index = clients.index(client)
    nick = nicknames[index]
    return nick

def fillmotd():
    now = datetime.now()
    return motd.format(year=now.year, month=now.month, day=now.day, hour=now.hour, minute=now.minute, second=now.second)

print("Server started - MOTD:")
print(fillmotd())

def handle(client):
    while True:
        try:
            # Broadcasting Messages
            message = client.recv(1024).decode('utf-8')

            if not message:
                print("client dropped")
                break

            message = Message(message)

            if message.command == "MESSAGE":
                now = datetime.now()
                broadcast(f"{now.hour}:{now.minute} - {message.payload[0]}", client)

            if message.command == "MOTD":
                sendtoclient(client, fillmotd())

            if message.command == "PRIVMESSAGE":
                sendtonick(message.payload[0], message.payload[1])

            if message.command == "AWAY":
                broadcast(f"{clienttonick(client)} is afk!", client) 

            if message.command == "BACK":
                broadcast(f"{clienttonick(client)} has returned!", client) 

            if message.command == "WHO":
                sendtoclient(client, ",".join(nicknames))

        except:
            # Removing And Closing Clients
            try:
                index = clients.index(client)
                nickname = nicknames[index]
                broadcast('{} left!'.format(nickname).encode('utf-8'), client)
                nicknames.remove(nickname)
                clients.remove(client)
                client.close()
                break
            except:
                # This should ONLY HAPPEN IF SOMEBODY CTRL+Cs. IF NOT REWRITE THIS.
                # Note: Possibly caused due to prematurely removing the client due to ???
                print("Man I dont even care anymore fuck you! Ctrl+c on my program? The nerve, just fuck you man!")
                broadcast("Some dumb asshole USED CTRL + C!!! Run /WHO to try to piece together who it is, and tell me so i can kick their ass.", "OVERLORD OF THE UNIVERS")

def receive():
    while True:
        # Accept Connection
        client, address = server.accept()
        print("Connected with {}".format(str(address)))

        # Request And Store Nickname
        registered = False
        client.send('NAME'.encode('utf-8'))

        while not registered:
            nickname = Message(client.recv(1024).decode('utf-8'))
            nickname = nickname.payload[0]
            if nickname in nicknames:
                client.send('OCCUPIED'.encode('utf-8'))
            else:
                registered = True

        nicknames.append(nickname)
        clients.append(client)

        # Print And Broadcast Nickname
        broadcast('{} Joined!'.format(nickname), client)
        client.send('Connected to server!'.encode('utf-8'))

        # Start Handling Thread For Client
        thread = threading.Thread(target=handle, args=(client,))
        thread.start()

receive()