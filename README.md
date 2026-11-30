# Multi-Hosting

## Share the responsibility of hosting with your friends.

Multi-Hosting is a tool that allows multiple users to take turns hosting the same game server on their own computers.

When the current host wants to stop hosting, another user can take over and continue running the server from the latest saved state. Multi-Hosting manages the server lifecycle and synchronizes server data between hosts.

The goal is simple: **share the responsibility of hosting without requiring one person to keep their computer running 24/7.**

Your friends can host the server whenever they want, using their own computers, while keeping the same shared world and its progress.

# Features

* Start/Stop Minecraft server
IDK, not so much features now tbh.
### In plans
* Support to more games like: "Vintage Story", "ArmA3" for example.
* Quality of life features: ls, status, ... and other commands and stuff
* GUI in a future when everything else would be working fine.

# Requirements 

* Linux or Windows

# Installation 
For version v0.2.0.alpha
## Linux

* Go to releases
* Download `install.sh`
* Make it executable `chmod +x install.sh`
* Launch it

## Windows

* Go to releases
* Download `mb-server-setup.exe`
* Launch it

# First start

* Goto directory/folder where you want servers to download on your pc. Ex.`cd ~/servers` or `cd C:\Users\Admin\Servers`
* write `mb-server init` in the console.
* Paste the link to the 'Worker' from your smart friend
* Done.

# Usage

Currently Multi-Hosting is a CLI (working only in Console). To find out about all recent commands, type `mb-server -h` in your console.

Commands available in `v0.2.0.alpha`:

* init
* start [Server_Name]
* stop [Server_Name]

# The Cloud

Multi-hosting using **"CloudFlare R2 Object Storage"** as the cloud storage for servers
You must have one for Multi-Hosting to work, its free until 10GB reached, but you should not trust me and go find out yourself.

Currently there is no way to setup cloud storage other than manually but i'll die trying to explain it here, so yall have to wait a little.

# Limitations

* Cloud needs to be setted up manually
* Small functionality
* Only one game supported
