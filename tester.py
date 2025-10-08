import random, sys, socket, struct, logging
#HHI
conTrie = 1
logfile = None
LOG_FILE = "logfile.log"


def test():
    """x = struct.pack("HHI", 0, 16129, 8)
    print(x)
    print(struct.calcsize("HHI"))
    print(sys.getsizeof(x))
    y = struct.unpack("HHI", x)
    print(y)
    try:
        # Host IP to send to.
        serverIP = '127.0.0.1'
        # Port to send to
        serverPort = 54321
        # Create the client socker
        # socket.AF_INET is for IPv4
        # socket.SOCK_STREAM is for TCP socket type
        clientSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Connect. The server socket should be listening.
        clientSocket.connect((serverIP, serverPort))
    except:
        global conTrie
        if conTrie <= 10:
            print("Cannot connect to server, reconnecting(" + str(conTrie) + ")")
            conTrie += 1
            test()
        else:
            print(conTrie)
            sys.exit()"""        

"""temp = 0
    for letter in am:
        temp += 1
        if temp > 5:
            print
        if letter.isdigit():"""


def main():
    #test()
    """max = "65535"
    subMsg = struct.pack("HHI", 0, int(max), 8)
    
    print (subMsg)
    print (sys.getsizeof(max))
    print (sys.getsizeof(int(max)))
    print (sys.getsizeof(subMsg))
    a, b, c = struct.unpack("HHI", subMsg)
    print (type(a))
    print (a)
    print (type(b))
    print (b)
    print (type(c))
    print (c)"""
    #print(struct.pack("H", 0))
    #print(struct.pack("H", 00000))
    #print("0000" > "00000")
    #am = "00123"
    #print(am.isdecimal() and am >= "00000" and am <= "65535" and len(am) == 5)
    """create_logfile()
    logfile.write("this is a test.\n")
    logfile.write("another test.")
    logfile.close()

def create_logfile():
    global logfile
    logfile = open("logfile.txt", "a")"""
    """nb = bytes("Thisisatest", 'utf-8')
    msg_padSize = (4 - len("Thisisatest") % 4) % 4
    print(nb)
    # Calculate the pad size
    # The padding size should be calculated as such:
    # As messages are 4 bytes aligned, we need to find how many bytes are in the name
    # Find the remainder of the bytes of the name divided by 4 (modulo)
    # This number is how much exceed from 4. So we need to subtract that from 4 in order to find how many bytes are needed.
    # However if the modulo is 0, then 4-modulo (padding) would be 4, which is not correct. It's already aligned!
    print(msg_padSize)"""

    """x = struct.pack("5x0s", "".encode())
    x1 = struct.pack("HHI", 0, 16129, 8)
    print(x)
    print(x1)
    print(struct.calcsize("HHI0xH"))
    print(struct.calcsize("HHI"))
    print(sys.getsizeof(x))
    print(sys.getsizeof(x1))
    y = struct.unpack("0s", x[5:5])[0].decode()
    y1 = struct.unpack("HHI", x1)
    print(y)
    print(bool(""))
    print(y1)"""
    asd = struct.pack("H", int(None))
    print(asd)
    print(struct.unpack("H", asd))

"""def asd():
    MESSAGES = {"SUBSCRIPTION": 0, "INFORMATION_REQUEST": 1, "FULL_NAME": 2, "PHONE_NUMBER": 3, "ADDRESS": 4, "TERMINATION": 5}
    INFORMATION = {"FULL_NAME": 0, "PHONE_NUMBER": 1, "ADDRESS": 2}
    ERRORS = {"ALL_GOOD": 0, "AM_NOT_CONSISTENT": 1, "UNKNOWN_INFORMATION_TYPE": 2, "PHONE_NUMBER_WRONG": 3, "FIRST_NAME_MISSING": 4, "LAST_NAME_MISSING": 5,
              "FATHER_NAME_MISSING": 6, "FULL_NAME_MISSING": 7, "FIRST_FATHER_NAME_MISSING": 8, "LAST_FATHER_NAME_MISSING": 9, "ALL_NAME_MISSING": 10,
              "POSTAL_CODE_MISSING": 11, "POSTAL_ADDRESS_MISSING": 12, "POSTAL_COUNTRY_MISSING": 13, "POSTAL_CODE_ADDRESS_MISSING": 14,
              "POSTAL_CODE_COUNTRY_MISSING": 15, "POSTAL_ADDRESS_COUNTRY_MISSING": 16, "ALL_POSTAL_MISSING": 17}
    return MESSAGES, INFORMATION, ERRORS"""

if __name__ == "__main__":
    main()