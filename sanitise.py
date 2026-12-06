#Imports declarations
from pathlib import Path
from random import randrange
import re

#Class to hold IP Addresses
class ipAddress:
    def __init__(self, ip_address: str):
        self.orig_ip_address = ip_address
        self.new_ip_address = self.gen_unique_ip()

    def generate_new_ip(self):
        #Start with ipAddress 0.0.0.0
        unpacked_ip_address = ["0","0","0","0"]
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
    #input_good = False
    while True:
        input_path = input("What directory would you like to sanitise? ")
        check_path = Path(input_path)
        if check_path.is_dir():
            #input_good = True
            #Check if path entered ends with /, if not, add one
            if input_path[:-1] == "/":
                return input_path
            else:
                input_path += "/"
                return input_path
        else: print(f"Invalid Path entered! {input_path} is not a directory.\n")
    

#Find all ip addresses in the input files
def find_all_addresses(input_directory: str, input_file: str):
    ip_address_set = set()
    with open(f"{input_directory}{input_file}") as current_file:
        ip_address_search_list = []
        for curr_line in current_file:
            ip_address_search = re.findall(ipv4_pattern, curr_line)
            ip_address_search_list = ip_address_search_list + ip_address_search
    #Previous seach can include slash notation, remove this
    for unformatted_ip_address in ip_address_search_list:
        formatted_ip_address = unformatted_ip_address.split("/")
        ip_address_set.add(formatted_ip_address[0].strip())
    #Create a new class object in a dictionary with key as original ip
    for ip_address in ip_address_set:
        ip_mapping_list.update({ip_address: ipAddress(ip_address)})

#Function to search files for ip addresses, and replace
def sanitise_ip_addresses(input_directory: str, input_file: str, index_list: list):
    new_text = []
    for number in index_list:
        with open(f"{input_directory}{input_file}") as current_file:
            for curr_line in current_file:
                if re.search(number, curr_line):
                    sanitised_text = re.sub(ip_mapping_list[number].orig_ip_address, ip_mapping_list[number].new_ip_address, curr_line)
                    new_text.append(sanitised_text)
                else:
                    new_text.append(curr_line)
    return new_text

def ask_for_which_addresess_to_randomise(input_list: dict):
    index_number = 0
    ip_list = []
    print("Found the following IPs:")
    for ip in input_list:
        print(f"[{index_number}]: {ip}")
        index_number += 1
        ip_list.append(ip)
    while True:
        list = input(f"Enter the numbers as a comma seperated list, e.g. 0,1,5: ")
        list = list.split(',')
        number_list = []
        valid_list = True
        for item in list:
            try:
                number_list.append(int(item))
            except ValueError:
                print(f"Error: {item} found in list, please try again")
                valid_list = False
        if valid_list:
            ip_to_randomise = []
            for number in number_list:
                ip_to_randomise.append(ip_list[number])
            return ip_to_randomise

def create_new_sanitised_file(input_directory: str, input_file: str, ip_index: list):
    cleaned_list = sanitise_ip_addresses(input_directory, input_file, ip_index)
    with open(f"{input_directory}/cleaned_{input_file}.txt", "w") as file_to_write:
        for line in cleaned_list:
            file_to_write.write(line)
    with open(f"{input_directory}/mapped-ips.txt", "w") as file_to_write:
        for ip in ip_index:
            file_to_write.write(f"Original: {ip_mapping_list[ip].orig_ip_address} - Mapped: {ip_mapping_list[ip].new_ip_address}\n")

#Main program
def main():
    print("-" * 30)
    input_directory = str(get_input_directory())
    print("-" * 30)
    print(f"Beginning scan of {input_directory}...")
    files_to_sanitise = get_files(input_directory)
    print(f"Following files found!\n{files_to_sanitise}")
    for file in files_to_sanitise:
        print(f"Processing {file} for IP addresses...")
        find_all_addresses(input_directory, file)
    ip_to_randomise = ask_for_which_addresess_to_randomise(ip_mapping_list)
    for file in files_to_sanitise:
        print(f"Sanitising {file} for IP addresses...")
        create_new_sanitised_file(input_directory, file, ip_to_randomise)
    print("Sanitisation complete! Mapped IPs are:")
    for ip in ip_to_randomise:
        print(f"Original: {ip_mapping_list[ip].orig_ip_address} - Mapped: {ip_mapping_list[ip].new_ip_address}")
    print("Mapped IPs have also been written to mapped-ips.txt in the input directory.")

#Only run if called directly, define global variables
if __name__ == "__main__":
    #Global variables
    ip_mapping_list = {}
    ipv4_pattern = "(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(?:/[0-9]{1,2}| |$)"
    #Call main function
    main()