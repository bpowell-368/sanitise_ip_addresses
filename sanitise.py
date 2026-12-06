#Imports declarations
from pathlib import Path
from random import randrange
from tqdm import tqdm
import re

#Class to hold IP Addresses
class ipAddress:
    def __init__(self, ip_address: str):
        self.orig_ip_address = ip_address
        self.new_ip_address = self.gen_unique_ip()

    def generate_new_ip(self):
        #Start with ipAddress 0.0.0.0
        unpacked_ip_address = [0,0,0,0]
        #Generate each octet randomly
        unpacked_ip_address[0] = str(randrange(1, 223))
        unpacked_ip_address[1] = str(randrange(1, 255))
        unpacked_ip_address[2] = str(randrange(1, 255))
        unpacked_ip_address[3] = str(randrange(1, 255))
        #Join each octet into a string with the '.' as a seperator
        new_ip_address = ".".join(unpacked_ip_address)
        return new_ip_address

    def gen_unique_ip(self):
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
def get_files(path_url: str):
    input_path_url = Path(path_url)
    file_list = []
    [file_list.append(file.name) for file in input_path_url.iterdir() if file.is_file()]
    return file_list

#Function to confirm requested directory is valid
def get_input_directory():
    input_good = False
    while not input_good:
        input_path = input("What directory would you like to sanitise? ")
        check_path = Path(input_path)
        if check_path.is_dir():
            input_good = True
            return input_path
        print(f"Invalid Path entered! {input_path} is not a directory.\n")

def find_all_addresses(input_directory: str, input_file: str):
    ip_address_set = set()
    with open(f"{input_directory}{input_file}") as current_file:
        ip_address_search_list = []
        text = current_file.readlines()
        for curr_line in text:
            ip_address_search = re.findall(ipv4_pattern, curr_line)
            ip_address_search_list = ip_address_search_list + ip_address_search
    for unformatted_ip_address in ip_address_search_list:
        formatted_ip_address = unformatted_ip_address.split("/")
        ip_address_set.add(formatted_ip_address[0].strip())
    for ip_address in ip_address_set:
        ip_mapping_list.update({ip_address: ipAddress(ip_address)})

#Function to search files for ip addresses, and replace
def sanitise_ip_addresses(input_directory: str, input_file: str):
    new_text = []
    with open(f"{input_directory}{input_file}") as current_file:
        text = current_file.readlines()
        for curr_line in text:
            ip_address_search = re.search(ipv4_pattern, curr_line)
            if ip_address_search:
                replacement_ip_address = ipAddress(ip_address_search.group(0))
                ip_mapping_list.append(replacement_ip_address)
                sanitised_text = re.sub(ipv4_pattern, replacement_ip_address.new_ip_address, curr_line)
                new_text.append(sanitised_text)
            else:
                new_text.append(curr_line)
    return new_text

#Main program
def main():
    print('-' * 30)
    input_directory = get_input_directory()
    files_to_sanitise = get_files(input_directory)
    for file in tqdm(files_to_sanitise):
        find_all_addresses(input_directory, file)
    print(ip_mapping_list)
    # for file in files_to_sanitise:
    #     cleaned_list = sanitise_ip_addresses(input_directory, file)
    #     with open(f"{input_directory}/cleaned_{file}.txt", "w") as file_to_write:
    #         for line in cleaned_list:
    #             file_to_write.write(line)
    # with open(f"{input_directory}/mapped-ips.txt", "w") as file_to_write:
    #     for ip in ip_mapping_list:
    #         file_to_write.write(f"Original: {ip.orig_ip_address} - Mapped: {ip.new_ip_address}\n")

#Only run if called directly, define global variables
if __name__ == "__main__":
    #Global variables
    ip_mapping_list = {}
    ipv4_pattern = "(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(?:/[0-9]{1,2}| |$)"
    #Call main function
    main()