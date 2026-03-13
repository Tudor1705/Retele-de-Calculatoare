import socket

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

def receive_full_message(sock):
    """
    Primeste mesaje de tipul: "LUNGIME MESAJ" (ex: "15 Success: Added")
    """
    try:
        # prima parte a datelor
        data = sock.recv(BUFFER_SIZE)
        if not data:
            return None

        # decodam si cautam spatiul care separa lungimea de continut
        string_data = data.decode('utf-8')
        first_space = string_data.find(' ')

        if first_space == -1:
            return f"Format invalid de la server: {string_data}"

        # Extragem lungimea așteptată
        try:
            message_length = int(string_data[:first_space])
        except ValueError:
            return "Eroare: Lungimea mesajului nu este un număr valid."

        # Conținutul primit în primul pachet (după spațiu)
        full_content = string_data[first_space + 1:]
        
        # 2. Continuăm să citim până ajungem la lungimea specificată
        # Calculăm lungimea în bytes pentru acuratețe, dar aici lucrăm pe caractere (UTF-8)
        while len(full_content) < message_length:
            more_data = sock.recv(BUFFER_SIZE)
            if not more_data:
                break
            full_content += more_data.decode('utf-8')

        return full_content
    except Exception as e:
        return f"Error: {e}"

def main():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            print(f"Conectat la server pe {HOST}:{PORT}")
            print("Comenzi disponibile: 'add <item>', 'get', 'remove <index>', 'exit'")

            while True:
                command = input('client> ').strip()
                if not command:
                    continue
                
                if command.lower() == 'exit':
                    break

                # IMPORTANT: Adăugăm \n pentru ca serverul să poată citi linia completă
                message = command + "\n"
                s.sendall(message.encode('utf-8'))

                # Așteptăm răspunsul formatat
                response = receive_full_message(s)
                
                if response is None:
                    print("Serverul a închis conexiunea.")
                    break
                    
                print(f"Server response: {response}")

    except ConnectionRefusedError:
        print("Eroare: Serverul nu este pornit sau portul este închis.")
    except Exception as e:
        print(f"Eroare neprevăzută: {e}")

if __name__ == "__main__":
    main()