import json
import os
import sys
import socket
from pathlib import Path
from platformdirs import user_config_path

date_format = "%Y%m%dT%H%M%S"

config_path = user_config_path("mb-server","MilBench", ensure_exists=True) / "config.json"

win = sys.platform == "win32"
linux = sys.platform.startswith("linux")
if not win and not linux:
    raise Exception("Unknown Platform")

HOST, PORT = "127.0.0.1", 65432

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
        # print("No config found")
        return {}

def load_cfg(config:dict):
    '''
    Rewrite current Config file by given one.
    '''

    with open(config_path,"w") as file:
        json.dump(config,file,indent=4)

def communicate(message:str)->str:
    if linux:
        if not os.path.exists("/tmp/mine_daemon.sock"):
            raise Exception("Daemon socket doesn't exist")
        
        client = socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
        client.connect("/tmp/mine_daemon.sock")
    elif win:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST,PORT))

    msg = (message + "\n").encode()

    client.send(msg)
    answer = client.recv(1024).decode()

    client.close()
    return answer

def path_to_str_server(path:Path, posix:bool = False):
    '''
    returns key of the server from its path.
    '''
    if posix:
        answ = path.relative_to(path.parent.parent).as_posix()
    else:
        answ = str(path.relative_to(path.parent.parent))
        
    return answ