# Client-Server Subscription Protocol

A Python implementation of a custom TCP-based subscription protocol for collecting and validating user information. This project implements the specification defined in `draft-haleplidis-unipi-project-00.txt`.

## Overview

The protocol enables a client to subscribe to a server and exchange personal information through a structured message format. The server validates all received data and can simulate network errors for testing resilience.

## Features

- **Custom Binary Protocol**: Implements a structured message format with proper padding and alignment
- **Multi-threaded Server**: Handles multiple concurrent client connections
- **Input Validation**: Both client-side and server-side validation of user data
- **Error Simulation**: 35% probability of simulated errors to test retry logic
- **Comprehensive Logging**: Server logs all operations to `logfile.log`
- **Automatic Reconnection**: Client attempts up to 10 reconnections on failure

## Protocol Flow

1. Client sends subscription request with identification number (AM)
2. Server requests information in random order:
   - Full Name (first, last, father's name)
   - Phone Number (10 digits, must start with 2 or 6)
   - Address (postal code, street, city)
3. Server validates each response
4. On success, server sends termination with "ALL_GOOD"
5. On error, server sends termination with specific error code

## Files

- `client.py` - Client implementation with input validation and message builders
- `server.py` - Multi-threaded server with validation logic and error simulation
- `tester.py` - Development testing utilities
- `draft-haleplidis-unipi-project-00.txt` - Protocol specification document

## Requirements

- Python 3.x
- Standard library only (no external dependencies)

## Usage

### Start the Server

```bash
python server.py
```

The server listens on `127.0.0.1:54321` and logs all activity to `logfile.log`.

### Run the Client

```bash
python client.py
```

Follow the prompts to enter:
- 5-digit identification number (00000-65535)
- Full name (English letters only)
- 10-digit phone number (must start with 2 or 6)
- Address details (postal code optional)

## Message Types

| Type | Code | Description |
|------|------|-------------|
| SUBSCRIPTION | 0 | Initial subscription request |
| INFORMATION_REQUEST | 1 | Server requests specific information |
| FULL_NAME | 2 | Client sends name information |
| PHONE_NUMBER | 3 | Client sends phone number |
| ADDRESS | 4 | Client sends address |
| TERMINATION | 5 | Connection termination (success or error) |

## Error Codes

The protocol defines 18 error codes covering:
- AM inconsistency
- Missing name fields (8 combinations)
- Phone number validation failures
- Missing address fields (7 combinations)
- Invalid protocol states

## Technical Details

- **Transport**: TCP (IPv4)
- **Message Alignment**: 4-byte boundaries with automatic padding
- **Encoding**: UTF-8 for strings
- **Byte Order**: Native (struct module default)
- **Timeout**: 5 seconds for client socket operations

## Notes

- The server randomly shuffles the order of information requests for each connection
- Simulated errors trigger a resend request (35% probability)
- All string inputs are validated for English letters only
- Postal code "00000" is treated as empty/optional
