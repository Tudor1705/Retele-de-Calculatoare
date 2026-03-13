import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK - record add"

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}"
            return "ERROR invalid key"

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK value deleted"
            return "ERROR invalid key"

    #metode noi
    
    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA|empty"
            # key=value,key2=value2
            items = [f"{k}={v}" for k, v in self.data.items()]
            return f"DATA|{','.join(items)}"

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
            return "all data deleted"

    def update(self, key, value):
        with self.lock:
            if key in self.data:
                self.data[key] = value
                return "Data updated"
            return "ERROR invalid key"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                val = self.data.pop(key)
                return f"DATA {val}"
            return "ERROR invalid key"

state = State()

def process_command(command_line):
    parts = command_line.split()
    if not parts:
        return "ERROR unknown command"

    cmd = parts[0].upper()
    args = parts[1:]

    try:
        if cmd == "ADD" and len(args) >= 2:
            return state.add(args[0], ' '.join(args[1:]))
        
        elif cmd == "GET" and len(args) == 1:
            return state.get(args[0])
        
        elif cmd == "REMOVE" and len(args) == 1:
            return state.remove(args[0])
        
        elif cmd == "LIST":
            return state.list_all()
        
        elif cmd == "COUNT":
            return state.count()
        
        elif cmd == "CLEAR":
            return state.clear()
        
        elif cmd == "UPDATE" and len(args) >= 2:
            return state.update(args[0], ' '.join(args[1:]))
        
        elif cmd == "POP" and len(args) == 1:
            return state.pop(args[0])
        
        elif cmd == "QUIT":
            return "QUIT_SIGNAL" # semnal pt a inchide thread ul
        
        else:
            return "ERROR unknown command or invalid parameters"
            
    except Exception as e:
        return f"ERROR internal: {str(e)}"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break


                command = data.decode('utf-8').strip()
                response = process_command(command)
                
                if response == "QUIT_SIGNAL":
                    client_socket.sendall(f"{len('Goodbye')} Goodbye".encode('utf-8'))
                    break
                
                # formatul de protocol: lungime mesaj
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

            except Exception as e:
                print(f"Error handling client: {e}")
                break
    print("[SERVER] Connection closed")

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,), daemon=True).start()

if __name__ == "__main__":
    start_server()

    #jfjhf fdfdsifn fidfhnjvdjkdfnfdn fjdfn