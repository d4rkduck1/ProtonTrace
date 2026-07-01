#!/usr/bin/env python3

# Python libraries
from datetime import datetime
import re
import sys

import requests


PROTON_PKS_URL = "https://api.protonmail.ch/pks/lookup"
REQUEST_TIMEOUT = 10
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")


# Color setup
class bcolors:
	OKGREEN = "\033[38;5;46m"
	PURPLE = "\033[38;5;177m"
	WARNING = "\033[93m"
	FAIL = "\033[91m"
	BOLD = "\033[1m"
	ENDC = "\033[0m"


def printAscii():
	"""
	ASCII Art
	"""
	print(f"{bcolors.PURPLE}" + r"""
    ____             __            ______                   
   / __ \_________  / /_____  ____/_  __/________ _________ 
  / /_/ / ___/ __ \/ __/ __ \/ __ \/ / / ___/ __ `/ ___/ _ \
 / ____/ /  / /_/ / /_/ /_/ / / / / / / /  / /_/ / /__/  __/
/_/   /_/   \____/\__/\____/_/ /_/_/ /_/   \__,_/\___/\___/ 
                                                            	                                          
	""" + f"{bcolors.ENDC}")


def printWelcome():
	welcome = """
ProtonTrace retrieves public key metadata for a given protonmail address.
"""
	print(welcome)


def normalize_email(email):
	return email.strip().lower()


def is_valid_email(email):
	return EMAIL_REGEX.fullmatch(email) is not None


def fetch_proton_pks(op, email):
	try:
		response = requests.get(
			PROTON_PKS_URL,
			params={"op": op, "search": email},
			timeout=REQUEST_TIMEOUT,
		)
	except requests.exceptions.Timeout:
		print(f"{bcolors.FAIL}Request timed out.{bcolors.ENDC}")
		return None
	except requests.exceptions.ConnectionError:
		print(f"{bcolors.FAIL}Network connection failed.{bcolors.ENDC}")
		return None
	except requests.exceptions.RequestException as error:
		print(f"{bcolors.FAIL}Request failed: {error}{bcolors.ENDC}")
		return None

	if response.status_code == 429:
		print(f"{bcolors.FAIL}Proton API rate limit reached. Try again later.{bcolors.ENDC}")
		return None
	if response.status_code >= 500:
		print(f"{bcolors.FAIL}Proton API is temporarily unavailable.{bcolors.ENDC}")
		return None
	if response.status_code != 200:
		print(f"{bcolors.FAIL}Unexpected Proton API response: HTTP {response.status_code}.{bcolors.ENDC}")
		return None

	return response.text


def parse_lookup_status(body_response):
	for line in body_response.splitlines():
		if line == "info:1:0":
			return False
		if line == "info:1:1":
			return True
	return None


def parse_key_metadata(body_response):
	fingerprint = None
	fingerprint_fallback = None
	timestamp = None
	encryption = None

	for line in body_response.splitlines():
		parts = line.split(":")
		if not parts:
			continue
		if parts[0] == "fpr" and len(parts) > 1 and parts[1]:
			fingerprint = parts[1].upper()
		elif parts[0] == "pub" and len(parts) >= 5:
			fingerprint_fallback = parts[1].upper() if parts[1] else None
			algorithm = parts[2]
			key_length = parts[3]
			if parts[4].isdigit():
				timestamp = int(parts[4])
			if key_length == "2048":
				encryption = "RSA 2048-bit"
			elif key_length == "4096":
				encryption = "RSA 4096-bit"
			elif algorithm == "22":
				encryption = "X25519"

	return timestamp, encryption, fingerprint or fingerprint_fallback


def print_key_metadata(body_response):
	timestamp, encryption, fingerprint = parse_key_metadata(body_response)
	if timestamp is not None:
		dtObject = datetime.fromtimestamp(timestamp)
		print("Creation date and time:", f"{bcolors.OKGREEN}{dtObject}{bcolors.ENDC}")
		print()
	if encryption is not None:
		print("Encryption:", encryption)
	if fingerprint is not None:
		print("Fingerprint:", fingerprint)


def ask_email():
	while True:
		mail = normalize_email(input("Email address: "))
		if is_valid_email(mail):
			return mail
		print("Invalid Email")


def checkValidityOneAccount():
	"""
	PROGRAM 1 : Test the validity of one protonmail account
	"""
	mail = ask_email()
	bodyResponse = fetch_proton_pks("index", mail)
	if bodyResponse is None:
		return

	lookup_status = parse_lookup_status(bodyResponse)
	if lookup_status is False:
		print("Protonmail email is " + f"{bcolors.FAIL}not valid{bcolors.ENDC}")
		return
	if lookup_status is not True:
		print(f"{bcolors.FAIL}Unable to parse Proton API response.{bcolors.ENDC}")
		return

	print("Protonmail email is " + f"{bcolors.OKGREEN}valid{bcolors.ENDC}")
	print_key_metadata(bodyResponse)

	bodyResponsePublicKey = fetch_proton_pks("get", mail)
	if bodyResponsePublicKey is not None:
		print(bodyResponsePublicKey)


# Entry point of the script
def main():
	printAscii()
	printWelcome()
	checkValidityOneAccount()


if __name__ == "__main__":
	try:
		main()
	except KeyboardInterrupt:
		print()
		sys.exit(130)
