import json
import os
import cloud
import settings
import psutil
from pathlib import Path
from uuid import uuid4
from platformdirs import user_config_path
from ipaddress import ip_address

config_template = {
    "worker_url": "",
    "device_id": None,
    "local_ip": None,
    "daemon": {},
    "directory": "",
    "sync_period": 3600,
    "servers": {},
    "lease": {}
}
server_cfg_template = {}

lease_dir_name = "lease/"

date_format = "%Y%m%dT%H%M%S%z"

config_path = user_config_path("mb-server","MilBench", ensure_exists=True) / "config.json"

def update_cfg_field(field:str, value):
    '''
    Updates one field of config,
    IF no config found, makes new one
    '''
    config = config_template
    config[field] = value

    try:
        with open(config_path,"r+") as file:
            cfg_file = json.load(file)

        if field not in cfg_file:
            raise Exception("Wrong field")

        cfg_file.update(field=value)
        with open(config_path,"w") as file:
            json.dump(cfg_file,file,indent=4)
    except:
        print("Creating new config")
        with open(config_path,"w") as file:
            json.dump(config,file,indent=4)

def get_cfg()->dict|None:
    """
    Returns config as dictionary
    Returns None if config not found.    
    """
    try:
        with open(config_path,"r") as file:
            cfg = json.load(file)
        return cfg
    except:
        print("No config found")
        return

def load_cfg(config:dict):
    '''
    Rewrite current Config file by given one.
    '''

    with open(config_path,"w") as file:
        json.dump(config,file,indent=4)

# def get_server_cfg(server_path:str):
#     cfg = cloud.get_file(server_path+"/"+"mbcfg.json")
#     default = {"server_path": server_path}
#     if not cfg:
#         return default

#     mb_cfg = json.load(cfg)
#     default.update(mb_cfg)

#     return default


def create_server_cfg(server_path:str) -> dict: # REMAKE AND RECONSIDER ABOUT mbcfg.json
    '''
    Returns dict with server config
    '''
    server_path = server_path.removesuffix("/")

    cfg = {"server_path": server_path}
    # mbcfg = cloud.get_file(server_path+'/'+"mbcfg.json")
    # if mbcfg:
    #     mbcfg = json.loads(mbcfg)
    #     cfg.update(mbcfg)

    current_archive = cloud.get_file(server_path+'/'+"current.json")
    if not current_archive:
        raise Exception("File current.json wasnt found in server directory")
    current_archive = json.loads(current_archive)
    cfg.update(current_archive)

    return cfg


def add_servers(config:dict):
    """
    Add server to unfinished config
    """
    games = cloud.get_directories()
    for g in games:
        if g == lease_dir_name:
            continue

        servers = cloud.get_directories(g)
        if not servers:
            continue

        for server_path in servers:

            server_path = server_path.removesuffix("/")
            server_name = server_path.removeprefix(g)

            config["servers"].update({server_name:create_server_cfg(server_path)})

def build_from_cloud(config):
    """
    Adds games, servers, leases from cloud to config
    """

    add_servers(config)
    update_lease(config)

def add_cwd(config):
    
    cur_dir = os.getcwd()
    if cur_dir != config["directory"]:
        config["directory"] = cur_dir

def update_lease(config:dict):

    config["lease"] = {}

    leases = cloud.list_files(lease_dir_name)
    if not leases:
        return

    for lease in leases:
        if lease["key"] == lease_dir_name:
            continue

        lease.update(cloud.get_custom_metadata(lease["key"]))
        lease_name = lease.get("key").removeprefix(lease_dir_name).removesuffix("/")

        config["lease"].update({lease_name:lease})

def add_device_id(config:dict):
    device_id = str(uuid4())
    config["device_id"] = device_id

def add_daemon(config:dict): # REWRITE WHEN GONNA ADD MORE DAEMONS
    try:
        respond = settings.communicate("about_me")
    except:
        return

    pid, server_path = respond.split("_",1)
    pid = str(pid)
    server_path = settings.path_to_str_server(Path(server_path),posix=True)

    config["daemon"].update({pid:server_path})

def add_local_ip(config:dict, ip:str):
    config["local_ip"] = ip

def clear_daemon(config:dict):

    for pid in list(config["daemon"].keys()):
        if not psutil.pid_exists(int(pid)):
            config["daemon"].pop(pid)

def update(suggest_init:bool = True):
    """
    Updates config
    """

    config = get_cfg()

    if not config and suggest_init:
        answ = input("Make this directory for servers? y/n ")
        if answ.lower() != "y":
            raise Exception("Write 'mb-server init' in the directory where you want servers to be downloaded")
        
        init()
        return
    elif config:
        clear_daemon(config)
        add_daemon(config)
        build_from_cloud(config)
        load_cfg(config)
    else:
        raise Exception("No config found, and doesnt suggest init.")

def init(args = None):
    try:
        
        while True:
            worker_url = input("Past link to the cloud here: ").rstrip("/")

            if worker_url.lower() == "exit":
                return
            elif cloud.check_worker_url(worker_url):
                break
            else:
                print("wrong url, try again or type \"exit\"")

        try:
            ip = str(ip_address(input("Past your local ip (ex. 26.171.139.182): ")))
        except ValueError:
            ip = "Unknown"

        config = config_template
        config["worker_url"] = worker_url

        load_cfg(config)
        cloud.init()
        

        add_cwd(config)
        add_device_id(config)
        add_local_ip(config, ip)
        build_from_cloud(config)

        load_cfg(config)

        print("Initialisation Done!")   
    except Exception as e:
        print("Failed to initialise! Abort.")
        print(e) # ADD -debug of -v for this print
        if config_path.exists():
            os.remove(config_path)