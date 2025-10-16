PaperMC Auto-Updater & Launcher

This is a simple, all-in-one tool to keep your PaperMC Minecraft server up-to-date and launch it with a single click.

It's designed for server owners who want to spend less time managing server files and more time playing. Just drop it in your server folder and run it!

Features

This tool automates the entire update and launch process:

Automatic Update Check: Instantly checks the PaperMC API for the latest available server version.

One-Click Download: If a new version is found, it downloads the latest .jar file for you.

Automatic Cleanup: Deletes any old paper-....jar files to keep your server folder tidy.

Start Script Management: Creates or updates your start.bat file to use the new server .jar with recommended performance flags.

Smart Launching:

If an update was performed, it waits 5 seconds before launching the server.

If you are already on the latest version, it launches the server instantly.

No Dependencies: The .exe file is completely self-contained. You do not need to install Python or any other software to use it.

How to Use

Using this tool is incredibly simple.

1. Download the Tool

Grab the latest version of update_and_launch.exe from the releases page.

2. Place it in Your Server Folder

Move the .exe file into your main Minecraft server directory. This is the folder that contains your world folder, plugins, server.properties, etc.

Your folder structure should look like this:

/Your_Minecraft_Server/
|-- plugins/
|-- world/
|-- server.properties
|-- update_and_launch.exe  <-- PLACE IT HERE


3. Run It!

Double-click update_and_launch.exe.

A console window will appear and show you the progress. It will either tell you that you're up-to-date or show the download and update process. Once it's done, it will automatically launch your server in a new window.

First-Time Server Setup

If you are starting a brand new server with this tool, you will need to accept the Minecraft EULA.

Run update_and_launch.exe once in an empty folder. It will download the latest server .jar and create a start.bat.

It will then try to start the server, which will fail and immediately close after creating new files.

Open the newly created eula.txt file.

Change the line eula=false to eula=true.

Save and close the file.

Run update_and_launch.exe again. Your server will now start correctly!

Troubleshooting & FAQ

My Antivirus says this is a virus! Is it safe?

Yes, it is completely safe. This is a false positive. Some antivirus programs are suspicious of executable files created from Python scripts (using PyInstaller). The tool only communicates with the official PaperMC API and manages files in its own folder. You can safely tell your antivirus to "allow" it.

The script closes instantly after I select a folder.

This script version no longer asks for a folder. If you are using an older version, please download the latest one, which automatically works in its current directory.

The server window opens and then closes right away.

This almost always means you haven't accepted the EULA yet. Please see the "First-Time Server Setup" section above.

About This Script

This tool was created with a Python script. For those interested in the source code, it is available at the following GitHub repository:

https://github.com/N0obye/PaperMC-updater