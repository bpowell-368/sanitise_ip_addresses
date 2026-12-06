#Imports declarations
from pathlib import Path
from random import randrange
import re

#Class to hold IP Addresses
class ipAddress:
    def __init__(self, ip_address: str):
        self.orig_ip_address = ip_address
        self.new_ip_address = self.gen_unique_ip()

    def generate_new_ip(self) -> str:
        #Start with ipAddress 0.0.0.0
        unpacked_ip_address = ["0","0","0","0"]
        #Generate each octet randomly
        unpacked_ip_address[0] = str(randrange(1, 223))
        unpacked_ip_address[1] = str(randrange(0, 255))
        unpacked_ip_address[2] = str(randrange(0, 255))
        unpacked_ip_address[3] = str(randrange(0, 255))
        #Join each octet into a string with the '.' as a seperator
        new_ip_address = ".".join(unpacked_ip_address)
        return new_ip_address

    def gen_unique_ip(self) -> str | None:
        ip_address = self.generate_new_ip()
        valid_ip = False
        existing_ip_address = []
        #Checks if an ipAddress object already exists in dictionary, if not, just return generated address
        if not ip_mapping_list:
            return ip_address
        #Builds a list of all ipAddressObjects already generated
        for ip_address_object in ip_mapping_list.keys():
            existing_ip_address.append(ip_mapping_list[ip_address_object].new_ip_address)
        #Checks whether address is unique in the list, if not, generate again
        while not valid_ip:               
            if ip_address not in existing_ip_address:
                valid_ip = True
                return ip_address
            else: ip_address = self.generate_new_ip()

#Function to get a list of files within the directory
def get_files(path_url: Path) -> list:
    file_list = []
    [file_list.append(file.name) for file in path_url.iterdir() if file.is_file()]
    return file_list

#Function to confirm requested directory is valid
def get_input_directory() -> Path:
    while True:
        input_path = Path(input("What directory would you like to sanitise? ")).expanduser()
        if input_path.is_dir():
            return input_path
        else: print(f"Invalid Path entered! {input_path} is not a directory.\n")
    

#Find all ip addresses in the input files
def find_all_addresses(input_directory: str | Path, input_file: str) -> None:
    ip_address_set = set()
    file_path = Path(input_directory) / input_file
    try:
        with file_path.open("r", encoding="utf-8") as current_file:
            ip_address_search_list = []
            for curr_line in current_file:
                ip_address_search_list.extend(re.findall(ipv4_pattern, curr_line))
    except UnicodeDecodeError:
        print(f"Error reading file: {file_path}, skipping...")
        return
    #Previous seach can include slash notation, remove this
    for unformatted_ip_address in ip_address_search_list:
        formatted_ip_address = unformatted_ip_address.split("/")
        ip_address_set.add(formatted_ip_address[0].strip())
    #Create a new class object in a dictionary with key as original ip
    for ip_address in ip_address_set:
        ip_mapping_list.update({ip_address: ipAddress(ip_address)})

def ask_for_which_addresess_to_randomise(ip_dict: dict[str, object]) -> list[str]:
    ip_list = list(ip_dict)
    print("Found the following IPs:")
    for index, ip in enumerate(ip_list):
        print(f"[{index}]: {ip}")
    
    while True:
        choices = input(f"Enter the numbers as a comma seperated list, e.g. 0,1,5 or 'all' for all: ").strip()
        if choices.lower() == "all":
            return ip_list

        selected_indexes: list[int] = []
        seen: set[int] = set()
        valid = True

        for item in choices.split(","):
            item = item.strip()
            if not item:
                print("Error: empty value found in selection, please try again")
                valid = False
                continue
            try:
                number = int(item)
            except ValueError:
                print(f"Error: {item!r} is not a valid number, please try again")
                valid = False
                continue
            if number < 0 or number >= len(ip_list):
                print(f"Error: {number} is out of range (0-{len(ip_list) - 1}), please try again")
                valid = False
                continue
            if number not in seen:
                seen.add(number)
                selected_indexes.append(number)

        if valid and selected_indexes:
            return [ip_list[number] for number in selected_indexes]

        if valid and not selected_indexes:
            print("No IPs selected, please try again")

def create_new_sanitised_file(input_path: Path, sanitised_path: Path, ip_addresses: dict[str, str]) -> None:
    cleaned_lines = sanitise_ip_addresses(input_path, ip_addresses)
    try:
        with sanitised_path.open("w", encoding="utf-8") as file_to_write:
            for line in cleaned_lines:
                file_to_write.write(line)
    except UnicodeEncodeError:
        print(f"Error writing to file: {sanitised_path}, skipping...")
        return

#Function to search files for ip addresses, and replace
def sanitise_ip_addresses(file_path: Path, ip_addresses: dict[str, str]) -> list[str]:
    pattern = re.compile(
        r"(?<![0-9])("
        + "|".join(re.escape(ip) for ip in sorted(ip_addresses, key=len, reverse=True))
        + r")(?![0-9])"
    )
    sanitised_text_list: list[str] = []
    try:
        with file_path.open("r", encoding="utf-8") as current_file:
            for curr_line in current_file:
                sanitised_text_list.append(pattern.sub(lambda match: ip_addresses[match.group(1)], curr_line))
    except UnicodeDecodeError:
        print(f"Error reading file: {file_path}, skipping...")
        return [f"Error reading file: {file_path}, skipping..."]
    return sanitised_text_list

#Main program
def main():
    print("-" * 30)
    input_directory = get_input_directory()
    print("-" * 30)
    print(f"Beginning scan of {str(input_directory)}...")
    files_to_sanitise = get_files(input_directory)
    print(f"Following files found!\n{files_to_sanitise}")
    for file in files_to_sanitise:
        print(f"Processing {file} for IP addresses...")
        find_all_addresses(input_directory, file)
    ip_to_randomise = ask_for_which_addresess_to_randomise(ip_mapping_list)
    selected = {
        ip_mapping_list[ip].orig_ip_address: ip_mapping_list[ip].new_ip_address
        for ip in ip_to_randomise
    }

    if not selected:
        return

    sanitised_directory = input_directory / "sanitised"
    sanitised_directory.mkdir(exist_ok=True)
    sanitised_mapped_ips_path = sanitised_directory / "mapped-ips.txt"

    for file in files_to_sanitise:
        print(f"Sanitising {file} for IP addresses...")
        create_new_sanitised_file(input_directory / file, sanitised_directory / file, selected)
    print("Sanitisation complete! Mapped IPs are:")
    for ip in ip_to_randomise:
        print(f"Original: {ip_mapping_list[ip].orig_ip_address} - Mapped: {ip_mapping_list[ip].new_ip_address}")
    with sanitised_mapped_ips_path.open("w", encoding="utf-8") as file_to_write:
        for ip in ip_to_randomise:
            file_to_write.write(f"Original: {ip_mapping_list[ip].orig_ip_address} - Mapped: {ip_mapping_list[ip].new_ip_address}\n")

    print("Mapped IPs have also been written to mapped-ips.txt in the input / sanitised directory.")

#Only run if called directly, define global variables
if __name__ == "__main__":
    #Global variables
    ip_mapping_list = {}
    ipv4_pattern = re.compile(
        r"(?<!\d)"
        r"((?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)"
        r"(?:/(?:3[0-2]|[12]?\d))?"
        r"(?!\d)"
    )
    #Call main function
    main()