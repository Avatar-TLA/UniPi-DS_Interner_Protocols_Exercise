from struct import pack, unpack, calcsize
import socket, random, threading, logging

LOG_FILE = "logfile.log"

def create_logfile():
    # Logging the server actions for each thread.
    logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format="%(asctime)s - %(threadName)s with ID: %(thread)d - %(message)s")
    logging.info("File opened with server startup.")

def create_dictionaries():
    MESSAGES = {"SUBSCRIPTION": 0, "INFORMATION_REQUEST": 1, "FULL_NAME": 2, "PHONE_NUMBER": 3, "ADDRESS": 4, "TERMINATION": 5}
    INFORMATION = {"FULL_NAME": 0, "PHONE_NUMBER": 1, "ADDRESS": 2, "SIMULATED_ERROR": 3}
    ERRORS = {"ALL_GOOD": 0, "AM_NOT_CONSISTENT": 1, "UNKNOWN_INFORMATION_TYPE": 2, "PHONE_NUMBER_WRONG": 3, "FIRST_NAME_MISSING": 4, "LAST_NAME_MISSING": 5,
              "FATHER_NAME_MISSING": 6, "FULL_NAME_MISSING": 7, "FIRST_FATHER_NAME_MISSING": 8, "LAST_FATHER_NAME_MISSING": 9, "ALL_NAME_MISSING": 10,
              "POSTAL_CODE_MISSING": 11, "POSTAL_ADDRESS_MISSING": 12, "POSTAL_CITY_MISSING": 13, "POSTAL_CODE_ADDRESS_MISSING": 14,
              "POSTAL_CODE_CITY_MISSING": 15, "POSTAL_ADDRESS_CITY_MISSING": 16, "ALL_POSTAL_MISSING": 17, "INVALID_STATE": 65535}
    return MESSAGES, INFORMATION, ERRORS

def termination_server_msg(error):
    error_messages = ["All went well, the connection is to be terminated.!", "Error#1 - AM is not consistent.", "Error#2 - Unknown Information Type.",
        "Error#3 - Phone Number incorrect.", "Error#4 - First Name not present.", "Error#5 - Last Name not present.", "Error#6 - Father's Name not present.",
        "Error#7 - Both First and Last Name not present.", "Error#8 - Both First and Father's Name not present.", "Error#9 - Both Last and Father's Name not present.",
        "Error#10 - All names not present.", "Error#11 - Postal Code missing.", "Error#12 - Postal Address missing.", "Error#13 - Postal City missing.",
        "Error#14 - Postal Code and Address missing.", "Error#15 - Postal Code and City missing.", "Error#16 - Postal Address and City missing.",
        "Error#17 - All fields from Postal data is missing.", "Invalid state."]
    return error_messages[error]

def get_padding(input_string):
    # Calculate the padding in a 4 bytes per "row" packet, knowing that the string starts in the 3rd byte position.
    return (4 - (len(input_string) + 2) % 4) % 4

def simulate_error(connection_socket, probability):
    # In case of a simulated error, the network buffer of the operating system will still have the bytes the client send on the previous message.
    # After the resend of the message, the network buffer will have the remaining bytes and then the resented message.
    # So, to deal with it, in this simulated case, we call recv on the socket with a big number, to clear the buffer before get the resented message.
    if random.random() < probability:
        connection_socket.recv(1024)#όχι 1024, το msg_size
        send_to_client(connection_socket, 1, 3)
        return True
    return False

def send_to_client(connection_socket, message_type, attribute_type):
    # Send a packet to client. It can be an information request or a termination message.
    try:
        connection_socket.sendall(pack("2HI", message_type, attribute_type, calcsize("2HI")))
        if message_type == 5:
            logging.info(f"Sending a termination message to the client. {termination_server_msg(attribute_type)}")
        else:
            INFORMATION = ["full name", "phone number", "address", "resend of the previous message"]
            logging.info(f"Sending an information request message for the {INFORMATION[attribute_type]} to the client.")
        return True
    except connection_socket.error:
        logging.info(f"Failed to send the response to the client, closing the socket. {connection_socket.error}.")
        return False

def check_am(connection_socket, subscription_am, input_am):
    # Checking if the am inserted is the same as first given at the subscription message.
    if not subscription_am == input_am:
        return send_to_client(connection_socket, 5, 1)
    return False

def check_full_name_msg(msg, ERRORS):
    # Unpacking the full name message and return an error or an all good message.
    # In case of a database, we can save the information from this function, or slightly modify it to return more values. 
    string_start = 0
    string_end = calcsize("H")
    first_name_length = unpack("H", msg[string_start:string_end])[0]
    string_start = string_end
    string_end += first_name_length
    first_name = unpack(f"{first_name_length}s", msg[string_start:string_end])[0].decode("utf-8")
    string_start = string_end + get_padding(first_name)
    string_end = string_start + calcsize("H")
    last_name_length = unpack("H", msg[string_start:string_end])[0]
    string_start = string_end
    string_end += last_name_length
    last_name = unpack(f"{last_name_length}s", msg[string_start:string_end])[0].decode("utf-8")
    string_start = string_end + get_padding(last_name)
    string_end = string_start + calcsize("H")
    father_name_length = unpack("H", msg[string_start:string_end])[0]
    string_start = string_end
    string_end += father_name_length
    father_name = unpack(f"{father_name_length}s", msg[string_start:string_end])[0].decode("utf-8")
    if not first_name:
        if not last_name:
            if not father_name:
                return ERRORS["ALL_NAME_MISSING"]
            return ERRORS["FULL_NAME_MISSING"]
        elif not father_name:
            return ERRORS["FIRST_FATHER_NAME_MISSING"]
        return ERRORS["FIRST_NAME_MISSING"]
    elif not last_name:
        if not father_name:
            return ERRORS["LAST_FATHER_NAME_MISSING"]
        return ERRORS["LAST_NAME_MISSING"]
    elif not father_name:
        return ERRORS["FATHER_NAME_MISSING"]
    return ERRORS["ALL_GOOD"]

def check_phone_number_msg(msg, ERRORS):
    # Unpacking the phone number message and return an error or an all good message.
    # In case of a database, we can save the information from this function, or slightly modify it to return more values.
    phone_number = unpack("10s", msg)[0].decode('utf-8')
    if phone_number.startswith(("2", "6")):
        return ERRORS["ALL_GOOD"]
    return ERRORS["PHONE_NUMBER_WRONG"]

def check_address_msg(msg, ERRORS):
    # Unpacking the address message and return an error or an all good message.
    # In case of a database, we can save the information from this function, or slightly modify it to return more values.
    postal_code = unpack("H", msg[0:calcsize("H")])[0]
    street_length = unpack("H", msg[calcsize("HH"):calcsize("HHH")])[0]
    string_end = calcsize("HHH")
    string_start = calcsize("HHH")
    string_end += street_length
    street = unpack(f"{street_length}s", msg[string_start:string_end])[0].decode("utf-8")
    string_start = string_end + get_padding(street)
    string_end = string_start + calcsize("H")
    city_length = unpack("H", msg[string_start:string_end])[0]
    string_start = string_end
    string_end += city_length
    city = unpack(f"{city_length}s", msg[string_start:string_end])[0].decode("utf-8")
    if not postal_code:
        if not street:
            if not city:
                return ERRORS["ALL_POSTAL_MISSING"]
            return ERRORS["POSTAL_CODE_ADDRESS_MISSING"]
        elif not city:
            return ERRORS["POSTAL_CODE_CITY_MISSING"]
        return ERRORS["POSTAL_CODE_MISSING"]
    elif not street:
        if not city:
            return ERRORS["POSTAL_ADDRESS_CITY_MISSING"]
        return ERRORS["POSTAL_ADDRESS_MISSING"]
    elif not city:
        return ERRORS["POSTAL_CITY_MISSING"]
    return ERRORS["ALL_GOOD"]

def client_thread(connection_socket):
    MESSAGES, INFORMATION, ERRORS = create_dictionaries()
    info_types = [INFORMATION["FULL_NAME"], INFORMATION["PHONE_NUMBER"], INFORMATION["ADDRESS"]]
    random.shuffle(info_types)
    # Create a list of possible information request messages, and shuffle it to pop random request each time, on each different run/socket.
    logging.info(f"Server Socket port: {connection_socket.getsockname()}, Client Socket port: {connection_socket.getpeername()}.")
    while True:
        response = 0
        try:
            msg = connection_socket.recv(calcsize("2HI"))
            logging.info("Receiving the first 8 bytes from the client.")
        except connection_socket.error:
            logging.info(f"Failed to receive the data, closing the socket. {connection_socket.error}.")
            break
        msg_type, msg_am, msg_length = unpack("2HI", msg)
        if msg_type == MESSAGES["SUBSCRIPTION"]:
            subscription_am = msg_am
            if send_to_client(connection_socket, MESSAGES["INFORMATION_REQUEST"], info_types.pop()):
                continue
            break
        elif msg_type == MESSAGES["FULL_NAME"]:
            if simulate_error(connection_socket, 0.35):
                continue
            if check_am(connection_socket, subscription_am, msg_am):
                break
            response = check_full_name_msg(connection_socket.recv(msg_length - calcsize("2HI")), ERRORS)
        elif msg_type == MESSAGES["PHONE_NUMBER"]:
            if simulate_error(connection_socket, 0.35):
                continue
            if check_am(connection_socket, subscription_am, msg_am):
                break
            response = check_phone_number_msg(connection_socket.recv(msg_length - calcsize("2HI")), ERRORS)
            # Length of phone message is actually 20, but length variable is value 18 as given in the exercise. So we call a 2 byte receive to clear the network buffer.
            connection_socket.recv(2)
        elif msg_type == MESSAGES["ADDRESS"]:
            if simulate_error(connection_socket, 0.35):
                continue
            if check_am(connection_socket, subscription_am, msg_am):
                break
            response = check_address_msg(connection_socket.recv(msg_length - calcsize("2HI")), ERRORS)
        elif msg_type == MESSAGES["TERMINATION"]:
            msg_notification = msg_am
            if msg_notification == ERRORS["UNKNOWN_INFORMATION_TYPE"]:
                logging.info(f"{termination_server_msg(msg_notification)}. Closing the socket.")
                break
            logging.info(f"Client sent termination message with {termination_server_msg(msg_notification)}. Something went wrong. Closing the socket.")
            break
        else:
            logging.info(f"Invalid message code {msg_type}. Something went wrong. Closing the socket.")
            break
        if response:
                send_to_client(connection_socket, MESSAGES["TERMINATION"], response)
                break
        if len(info_types) == 0:
            send_to_client(connection_socket, MESSAGES["TERMINATION"], ERRORS["ALL_GOOD"])
            break
        send_to_client(connection_socket, MESSAGES["INFORMATION_REQUEST"], info_types.pop())
    connection_socket.close()

def new_connections(server_socket):
    connection_socket, addr = server_socket.accept()
    print(connection_socket)
    print(addr)
    # Listen and wait for connection.
    # Once a connection is made it returns two values, the conn will have the connection socket and the addr will have the address
    # These will be passed to the Thread to handle the connection. The main program will go on.
    threading.Thread(target=client_thread, args=(connection_socket,)).start()
    logging.info(f"New thread number: {threading.active_count()}.")

def start_server():
    server_ip = "127.0.0.1"
    server_port = 54321
    # Create the server socket (IPv4, TCP).
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((server_ip, server_port))
        logging.info(f"The server is ready to receive at port {server_port}.")
    except socket.error:
        logging.info(f"Server failed to bind socket. {socket.error}.")
    server_socket.listen()
    while True:
        new_connections(server_socket)

def main():
    create_logfile()
    start_server()

if __name__ == "__main__":
    main()