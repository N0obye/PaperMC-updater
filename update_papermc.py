import cloudscraper
import requests  # For error handling
import os
import re
import json
import sys
import subprocess
import time

# --- GLOBAL SESSION OBJECT ---
SESSION = cloudscraper.create_scraper()

def get_current_jar_info(server_dir):
    """Scans the server directory for a paper-*.jar file and parses its version and build."""
    jar_pattern = re.compile(r"paper-([0-9a-zA-Z.-]+)-(\d+)\.jar")
    try:
        for filename in os.listdir(server_dir):
            match = jar_pattern.match(filename)
            if match:
                version, build = match.groups()
                return version, int(build)
    except FileNotFoundError:
        print(f"Error: Directory not found: {server_dir}")
        return None, None
    return None, None

def get_latest_version():
    """Fetches the LATEST available Minecraft version supported by PaperMC."""
    try:
        response = SESSION.get("https://api.papermc.io/v2/projects/paper")
        response.raise_for_status()
        data = response.json()
        versions = data.get('versions', [])
        if not versions:
            print("Could not find any versions from the API.")
            return None
        latest_version = versions[-1]
        print(f"Latest available version found: {latest_version}")
        return latest_version
    except requests.exceptions.RequestException as e:
        print(f"Error fetching versions: {e}")
        return None
    except (KeyError, IndexError):
        print("Could not parse version data from the API response.")
        return None

def get_latest_build(version):
    """Fetches the LATEST build number for a given version."""
    try:
        version_url = f"https://api.papermc.io/v2/projects/paper/versions/{version}"
        response = SESSION.get(version_url)
        response.raise_for_status()
        version_data = response.json()
        if version_data.get('builds'):
            latest_build = version_data['builds'][-1]
            print(f"Latest available build found: {latest_build}")
            return latest_build
        else:
            print(f"No builds found for version {version}.")
            return None
    except requests.exceptions.RequestException as e:
        print(f"\nError fetching builds: {e}")
        return None
    except (KeyError, IndexError):
        print("\nCould not parse build data from the API response.")
        return None

def download_server_jar(version, build, server_dir):
    """Downloads the PaperMC JAR, downloading to a temp file and verifying the final size."""
    jar_name = f"paper-{version}-{build}.jar"
    download_url = f"https://api.papermc.io/v2/projects/paper/versions/{version}/builds/{build}/downloads/{jar_name}"
    download_path = os.path.join(server_dir, jar_name)
    download_path_temp = download_path + ".tmp"

    try:
        print(f"\nDownloading {jar_name}...")
        with SESSION.get(download_url, stream=True, allow_redirects=True, timeout=30) as r:
            r.raise_for_status()
            total_size = int(r.headers.get('content-length', 0))
            bytes_downloaded = 0
            
            with open(download_path_temp, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        bytes_downloaded += len(chunk)
                        if total_size > 0:
                            progress = (bytes_downloaded / total_size) * 100
                            print(f"\rProgress: {progress:.2f}%", end="")
                        else:
                            print(f"\rDownloaded: {bytes_downloaded / 1024 / 1024:.2f} MB", end="")
        
        print("\nDownload finished. Verifying file...")
        actual_size = os.path.getsize(download_path_temp)
        MINIMUM_JAR_SIZE = 10 * 1024 * 1024
        
        if actual_size < MINIMUM_JAR_SIZE:
            print(f"\nError: Downloaded file size ({actual_size / 1024 / 1024:.2f} MB) is too small.")
            os.remove(download_path_temp)
            return None

        os.replace(download_path_temp, download_path)
        print("Verification successful!")
        return jar_name

    except requests.exceptions.RequestException as e:
        print(f"\nError during download: {e}")
        if os.path.exists(download_path_temp):
            os.remove(download_path_temp)
        return None

def cleanup_old_jars(current_jar_name, server_dir):
    """Deletes any old paper-*.jar files."""
    print("Checking for old JARs to clean up...")
    for filename in os.listdir(server_dir):
        if filename.startswith('paper-') and filename.endswith('.jar') and filename != current_jar_name:
            try:
                file_path = os.path.join(server_dir, filename)
                os.remove(file_path)
                print(f"Deleted old JAR: {filename}")
            except OSError as e:
                print(f"Error deleting {filename}: {e}")

def update_start_bat(jar_name, server_dir):
    """Creates or updates a start.bat file in the specified server directory."""
    bat_filename = "start.bat"
    bat_path = os.path.join(server_dir, bat_filename)
    new_content = f"""@echo off
java -Xms1G -Xmx6G -XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:+AlwaysPreTouch -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1HeapRegionSize=8M -XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 -XX:G1MixedGCCountTarget=4 -XX:InitiatingHeapOccupancyPercent=15 -XX:G1MixedGCLiveThresholdPercent=90 -XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=32 -XX:+PerfDisableSharedMem -XX:MaxTenuringThreshold=1 -Dusing.aikars.flags=https://mcflags.emc.gs -Daikars.new.flags=true -jar {jar_name} --nogui
pause
"""
    if not os.path.exists(bat_path):
        print(f"'{bat_filename}' not found. Creating a new one...")
        with open(bat_path, 'w') as f:
            f.write(new_content)
        print(f"'{bat_filename}' created successfully.")
    else:
        print(f"Updating '{bat_filename}'...")
        try:
            with open(bat_path, 'r') as f:
                content = f.read()
            updated_content = re.sub(
                r'^(java .* -jar )paper-.*\.jar( .*)',
                fr'\1{jar_name}\2',
                content,
                flags=re.MULTILINE | re.IGNORECASE
            )
            if updated_content == content:
                print(f"Could not find a line to update in '{bat_filename}'. Overwriting with recommended settings.")
                updated_content = new_content
            with open(bat_path, 'w') as f:
                f.write(updated_content)
            print(f"'{bat_filename}' updated successfully.")
        except IOError as e:
            print(f"Error reading or writing to {bat_filename}: {e}")

def run_server(server_dir):
    """Starts the server by running the start.bat file in a new console window."""
    bat_path = os.path.join(server_dir, "start.bat")
    
    if not os.path.exists(bat_path):
        print("\nError: 'start.bat' not found. Cannot start the server.")
        print("Please run the updater once to generate it.")
        input("Press Enter to exit...")
        return

    print("\n--- Starting the server ---")
    try:
        subprocess.Popen([bat_path], cwd=server_dir, creationflags=subprocess.CREATE_NEW_CONSOLE)
        print("Server is starting in a new window. This updater will now close.")
    except Exception as e:
        print(f"\nFailed to start the server: {e}")
        input("Press Enter to exit...")

def main():
    """Main function to run the update and launch process."""
    server_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    print(f"Server directory set to: {server_dir}")
    
    # --- Step 1: Get LATEST info from API ---
    print("\n--- Checking for latest version online ---")
    latest_version = get_latest_version()
    if not latest_version:
        input("Press Enter to exit...")
        return

    latest_build = get_latest_build(latest_version)
    if not latest_build:
        input("Press Enter to exit...")
        return

    # --- Step 2: Get CURRENT info from local folder ---
    current_version, current_build = get_current_jar_info(server_dir)

    # --- Step 3: Compare and decide ---
    if current_version == latest_version and current_build == latest_build:
        print(f"\nYou are already running the latest version: Paper {current_version}-{current_build}")
        run_server(server_dir)
        return

    # --- Step 4: If update is needed, proceed ---
    print("\n--- Update required ---")
    if current_version:
        print(f"Current version: {current_version}-{current_build}")
        print(f"New version available: {latest_version}-{latest_build}")
    else:
        print(f"No server JAR found. Downloading latest version: {latest_version}-{latest_build}")

    new_jar_name = f"paper-{latest_version}-{latest_build}.jar"
    cleanup_old_jars(new_jar_name, server_dir)

    new_jar_file = download_server_jar(latest_version, latest_build, server_dir)
    if not new_jar_file:
        input("Press Enter to exit...")
        return
    
    update_start_bat(new_jar_file, server_dir)
    print("\nProcess finished! Your server is now up to date.")
    
    print("Starting server in 5 seconds...")
    time.sleep(5)
    
    run_server(server_dir)

if __name__ == "__main__":
    main()