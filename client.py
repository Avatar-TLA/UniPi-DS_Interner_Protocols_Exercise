from struct import pack, unpack, calcsize
from re import match
from sys import exit
import socket

def create_dictionaries():
    # Message codes.
    MESSAGES = {"SUBSCRIPTION": 0, "INFORMATION_REQUEST": 1, "FULL_NAME": 2, "PHONE_NUMBER": 3, "ADDRESS": 4, "TERMINATION": 5}
    INFORMATION = {"FULL_NAME": 0, "PHONE_NUMBER": 1, "ADDRESS": 2, "SIMULATED_ERROR": 3}
    ERRORS = {"ALL_GOOD": 0, "AM_NOT_CONSISTENT": 1, "UNKNOWN_INFORMATION_TYPE": 2, "PHONE_NUMBER_WRONG": 3, "FIRST_NAME_MISSING": 4, "LAST_NAME_MISSING": 5,
              "FATHER_NAME_MISSING": 6, "FULL_NAME_MISSING": 7, "FIRST_FATHER_NAME_MISSING": 8, "LAST_FATHER_NAME_MISSING": 9, "ALL_NAME_MISSING": 10,
              "POSTAL_CODE_MISSING": 11, "POSTAL_ADDRESS_MISSING": 12, "POSTAL_CITY_MISSING": 13, "POSTAL_CODE_ADDRESS_MISSING": 14,
              "POSTAL_CODE_CITY_MISSING": 15, "POSTAL_ADDRESS_CITY_MISSING": 16, "ALL_POSTAL_MISSING": 17, "INVALID_STATE": 65535}
    return MESSAGES, INFORMATION, ERRORS

def termination_server_msg(msg_notification, ERRORS):
    error_messages = {
        ERRORS["ALL_GOOD"]: "All went well, the connection is to be terminated.!",
        ERRORS["AM_NOT_CONSISTENT"]: "Error#1 - AM is not consistent.",
        ERRORS["UNKNOWN_INFORMATION_TYPE"]: "Error#2 - Unknown Information Type.",
        ERRORS["PHONE_NUMBER_WRONG"]: "Error#3 - Phone Number incorrect.",
        ERRORS["FIRST_NAME_MISSING"]: "Error#4 - First Name not present.",
        ERRORS["LAST_NAME_MISSING"]: "Error#5 - Last Name not present.",
        ERRORS["FATHER_NAME_MISSING"]: "Error#6 - Father's Name not present.",
        ERRORS["FULL_NAME_MISSING"]: "Error#7 - Both First and Last Name not present.",
        ERRORS["FIRST_FATHER_NAME_MISSING"]: "Error#8 - Both First and Father's Name not present.",
        ERRORS["LAST_FATHER_NAME_MISSING"]: "Error#9 - Both Last and Father's Name not present.",
        ERRORS["ALL_NAME_MISSING"]: "Error#10 - All names not present.",
        ERRORS["POSTAL_CODE_MISSING"]: "Error#11 - Postal Code missing.",
        ERRORS["POSTAL_ADDRESS_MISSING"]: "Error#12 - Postal Address missing.",
        ERRORS["POSTAL_CITY_MISSING"]: "Error#13 - Postal City missing.",
        ERRORS["POSTAL_CODE_ADDRESS_MISSING"]: "Error#14 - Postal Code and Address missing.",
        ERRORS["POSTAL_CODE_CITY_MISSING"]: "Error#15 - Postal Code and City missing.",
        ERRORS["POSTAL_ADDRESS_CITY_MISSING"]: "Error#16 - Postal Address and City missing.",
        ERRORS["ALL_POSTAL_MISSING"]: "Error#17 - All fields from Postal data is missing.",
        ERRORS["INVALID_STATE"]: "Invalid state."}
    print(error_messages.get(msg_notification, "Unknown error code."))

def contains_only_english_letters(input_string):
    # Regex to check if the input string is empty or character only.
    return bool(match("^[A-Za-z]*$", input_string))

def contains_exactly_five_integers(input_string):
    # Input must be 00000-65535.
    # For am, we accept 00000 as valid, for postal code 00000 is the same as "". We pack integers, and in a real situation, if we send "00001" the server get "1".
    # So the server must fill the 0 if the value should be stored as "00001"
    return len(input_string) == 5 and input_string.isdecimal() and 0 <= int(input_string) <= 65535

def get_valid_string_input(prompt):
    # Get a valid string.
    while True:
        user_input = input(prompt)
        if contains_only_english_letters(user_input):
            return user_input
        print("Invalid input. Please enter only English letters.")

def get_valid_integer_input(prompt, case = 0):
    # Default case is for am check, case 1 is for postal code that we accept "" as an input.
    while True:
        user_input = input(prompt)
        if contains_exactly_five_integers(user_input):
            return user_input
        if case and user_input == "":
            return "0"
        print("Invalid input. Please enter a 5-digit.")

def get_phone_input():
    # Input must be 10 digits long. The server will check the validity of the number.
    while True:
        phone_num = input("Enter your phone number (10 digits):")
        if phone_num.isdecimal() and len(phone_num) == 10:
            return phone_num
        print("Invalid phone number. Please enter a 10-digit number.")

def get_padding(input_string):
    # Calculate the padding in a 4 bytes per "row" packet, knowing that the string starts in the 3rd byte position.
    return (4 - (len(input_string) + 2) % 4) % 4

def subscription_req(client_socket):
    # The subscription request packet builder.
    SUBSCRIPTION_MESSAGE = 0
    am = get_valid_integer_input("Enter your identification number (5 digits): ")
    try:
        client_socket.sendall(pack("2HI", SUBSCRIPTION_MESSAGE, int(am), calcsize("2HI")))
    except socket.error:
        print("Something went wrong with subscription request send.")

def full_name_req(client_socket):
    # The full name request packet builder.
    FULL_NAME_MESSAGE = 2
    am = get_valid_integer_input("Enter your identification number (5 digits): ")
    first_name = get_valid_string_input("Enter your first name: ")
    first_name_length = len(first_name)
    first_name_padding = get_padding(first_name)
    last_name = get_valid_string_input("Enter your last name: ")
    last_name_length = len(last_name)
    last_name_padding = get_padding(last_name)
    father_name = get_valid_string_input("Enter your father's name: ")
    father_name_length = len(father_name)
    father_name_padding = get_padding(father_name)
    msg_length = calcsize(f"2HIH{first_name_length}s{first_name_padding}xH{last_name_length}s{last_name_padding}xH{father_name_length}s{father_name_padding}x")
    full_name_msg = pack(f"2HIH{first_name_length}s{first_name_padding}xH{last_name_length}s{last_name_padding}xH{father_name_length}s{father_name_padding}x",
                          FULL_NAME_MESSAGE, int(am), msg_length, first_name_length, first_name.encode('utf-8'), last_name_length, last_name.encode('utf-8'),
                          father_name_length, father_name.encode('utf-8'))
    try:
        client_socket.sendall(full_name_msg)
    except socket.error:
        print("Something went wrong with full name request send.")
    return full_name_msg

def phone_number_req(client_socket):
    # The phone number request packet builder.
    PHONE_NUMBER_MESSAGE = 3
    am = get_valid_integer_input("Enter your identification number (5 digits): ")
    phone_num = get_phone_input()
    phone_num_msg = pack("2HI10s2x", PHONE_NUMBER_MESSAGE, int(am), calcsize("2HI10s"), phone_num.encode('utf-8'))
    try:
        client_socket.sendall(phone_num_msg)
    except socket.error:
        print("Something went wrong with phone number request send.")
    return phone_num_msg

def address_req(client_socket):
    # The address request packet builder.
    ADDRESS_MESSAGE = 4
    am = get_valid_integer_input("Enter your identification number (5 digits): ")
    postal_code = get_valid_integer_input("Enter the postal office code: ", 1)
    street = get_valid_string_input("Enter your street name: ")
    street_length = len(street)
    street_padding = get_padding(street)
    city = get_valid_string_input("Enter your city name: ")
    city_length = len(city)
    city_padding = get_padding(city)
    msg_length = calcsize(f"2HIH2xH{street_length}s{street_padding}xH{city_length}s{city_padding}x")
    address_msg = pack(f"2HIH2xH{street_length}s{street_padding}xH{city_length}s{city_padding}x", ADDRESS_MESSAGE, int(am), msg_length, int(postal_code),
                       street_length, street.encode('utf-8'), city_length, city.encode('utf-8'))
    try:
        client_socket.sendall(address_msg)
    except socket.error:
        print("Something went wrong with address request send.")
    return address_msg

def connect_to_server():
    server_ip = "127.0.0.1"
    server_port = 54321
    # Create the server socket (IPv4, TCP).
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Set a timeout of 5 seconds for socket operations.
    client_socket.settimeout(5)
    tries = 1
    while tries <= 10:
        try:
            client_socket.connect((server_ip, server_port))
            return client_socket
        except socket.error:
            print(f"Cannot connect to server, reconnecting ({tries})")
            tries += 1
    print("Cannot connect to server, try later.")
    exit("Exit without client connection!")

def main():
    MESSAGES, INFORMATION, ERRORS = create_dictionaries()
    cached_msg = None
    client_socket = connect_to_server()
    subscription_req(client_socket)
    while True:
        msg_type, msg_info_type, msg_length = unpack("2HI", client_socket.recv(calcsize("2HI")))
        if msg_type == MESSAGES["INFORMATION_REQUEST"]:
            if msg_info_type == INFORMATION["FULL_NAME"]:
                cached_msg = full_name_req(client_socket)
            elif msg_info_type == INFORMATION["PHONE_NUMBER"]:
                cached_msg = phone_number_req(client_socket)
            elif msg_info_type == INFORMATION["ADDRESS"]:
                cached_msg = address_req(client_socket)
            elif msg_info_type == INFORMATION["SIMULATED_ERROR"]:
                print("Server requested a resend of the previous message.")
                client_socket.sendall(cached_msg)
            else:
                client_socket.sendall(pack("2HI", MESSAGES["TERMINATION"], ERRORS["UNKNOWN_INFORMATION_TYPE"], calcsize("2HI")))
                break
        elif msg_type == MESSAGES["TERMINATION"]:
            msg_notification = msg_info_type
            termination_server_msg(msg_notification, ERRORS)
            break
        else:
            print(f"Invalid message code {msg_type}. Something went wrong. Closing the socket.")
            client_socket.sendall(pack("2HI", MESSAGES["TERMINATION"], ERRORS["INVALID_STATE"], calcsize("2HI")))
            break
    client_socket.close()
    return None

if __name__ == "__main__":
    main()