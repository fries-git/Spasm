import socket
import threading
from datetime import datetime
import random

motd = "Welcome to Spasm! Its currently: {year}/{month}/{day} - {hour}:{minute}:{second}"

now = datetime.now()
start = "Server started: {year}/{month}/{day} - {hour}:{minute}:{second}".format(year=now.year, month=now.month, day=now.day, hour=now.hour, minute=now.minute, second=now.second)

clients = []
nicknames = []
addresses = []
statuses = []

def setupserver(host = '0.0.0.0', port = 5500):
    global server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen()
    
def printmsg(message):
    try:
        print(message.decode('utf-8'))
    except:
        print(message)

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
    printmsg(message)
    for client in clients:
        if client != fromclient:
            client.send(message.encode('utf-8'))

def sendtonick(message, nickname):
    printmsg(message)
    if nickname in nicknames:
        index = nicknames.index(nickname)
        client = clients[index]
        client.send(message.encode('utf-8'))

def sendtoclient(client, message):
    printmsg(message)
    client.send(message.encode('utf-8'))

def clienttonick(client):
    index = clients.index(client)
    nick = nicknames[index]
    return nick

def nicktoclient(nickname):
    index = nicknames.index(nickname)
    client = clients[index]
    return client

def fillmotd():
    now = datetime.now()
    return motd.format(year=now.year, month=now.month, day=now.day, hour=now.hour, minute=now.minute, second=now.second)

def updateinfo(client, type, value):
    index = clients.index(client)
    if type == "status":
        statuses[index] = value

def getinfo(nickname, type):
    index = nicknames.index(nickname)
    if type == "status":
        return statuses[index]

print(f"Server started - MOTD: {fillmotd()}")

def handle(client):
    while True:
        try:
            # Broadcasting Messages
            message = client.recv(1024).decode('utf-8')

            if not message:
                print("client dropped")
                break

            message = Message(message)

            # THE CHAIN OF DESPAIR AND SORROW

            if message.command == "MESG":
                now = datetime.now()
                broadcast(f"{message.payload[0]}", client)

            elif message.command == "MOTD":
                sendtoclient(client, fillmotd())

            elif message.command == "PRIV":
                for nick in message.payload[1:]:
                    try:
                        sendtonick(nick, message.payload[0])
                    except:
                        sendtoclient(client, f"Error: User: {nick} is not online.")

            elif message.command == "AWAY":
                broadcast(f"{clienttonick(client)} is afk!", client) 

            elif message.command == "BACK":
                broadcast(f"{clienttonick(client)} has returned!", client) 

            elif message.command == "WHOM":
                sendtoclient(client, ",".join(nicknames))

            elif message.command == "ISON":
                if message.payload[0] in nicknames:
                    sendtoclient(f"{message.payload[0]} is online!")
                else:
                    sendtoclient(f"{message.payload[0]} is offline!")

            elif message.command == "INFO":
                sendtoclient(client, start)

            elif message.command == "MEDO":
                updateinfo(client, "status", message.payload[0])
                sendtoclient(client, f"Status: {message.payload[0]}")

            elif message.command == "HEDO":
                sendtoclient(client, getinfo(message.payload[0], "status")) 

            elif message.command == "PISS":
                sendtoclient(client, "Why would you do that?")

            elif message.command == "RPSG":
                rpshand=["Rock", "Paper", "Scissors"]
                broadcast(f"{clienttonick(client)} used RPS and got: {random.choice(rpshand)}")
                
        except:
            # Removing And Closing Clients
            try:
                index = clients.index(client)
                nickname = nicknames[index]
                address = addresses[index]
                status = statuses[index]

                broadcast('{} disconnected!'.format(nickname).encode('utf-8'), client)
                nicknames.remove(nickname)
                clients.remove(client)
                addresses.remove(address)
                statuses.remove(status)
                client.close()
                break
            except:
                # This should ONLY HAPPEN IF SOMEBODY CTRL+Cs. IF NOT REWRITE THIS.
                # Note: Possibly caused due to prematurely removing the client due to an error with not shutting down the connection properly because of keyb interrupt?
                print("Man I dont even care anymore fuck you! Ctrl+c on my program? The nerve, just fuck you man!")
                broadcast("Some dumb asshole USED CTRL + C!!! Run /WHO to try to piece together who it is, and tell me so I can kick their ass. Except, OH WAIT!!! THAT WON'T FUCKING WORK BECAUSE I COULDN'T DELETE THE CONNECTION!!! WOW!!!", "OVERLORD OF THE UNIVERSE")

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
        addresses.append(address)
        statuses.append(None)

        # Print And Broadcast Nickname
        broadcast('{} Joined!'.format(nickname), client)
        client.send('CONNECTED'.encode('utf-8'))

        # Start Handling Thread For Client
        thread = threading.Thread(target=handle, args=(client,))
        thread.start()

setupserver()
receive()