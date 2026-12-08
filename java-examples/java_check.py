import os
import re
import shlex
import shutil
import subprocess
import sys

"""This script reads the README.md file, extracts java commands and corresponding sample files, executes the java commands, checks that said commands run properly, and updates the sample files with the output."""

healthy_scripts = []
unhealthy_scripts = []
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
README_PATH = os.path.join(BASE_DIR, "README.md")
GRADLE_USER_HOME = os.path.join(BASE_DIR, ".gradle-user-home")

def check_java_installation():
    try:
        subprocess.run(["java", "--version"], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Java is not installed or not accessible.", file=sys.stderr)
        sys.exit(1)

def execute_java(command):
    """Runs a java gradlew test command and returns the raw output."""
    try:
        os.makedirs(GRADLE_USER_HOME, exist_ok=True)
        gradle_env = os.environ.copy()
        gradle_env.setdefault("GRADLE_USER_HOME", GRADLE_USER_HOME)
        
        cmd_args = shlex.split(command)
        if sys.platform == "win32" and cmd_args and cmd_args[0] == "./gradlew":
            gradle_path = shutil.which("gradle")
            if os.path.exists(os.path.join(BASE_DIR, "gradlew.bat")):
                cmd_args[0] = "gradlew.bat"
            elif gradle_path:
                cmd_args[0] = gradle_path
            else:
                cmd_args = ["sh"] + cmd_args
                
        result = subprocess.run(
            cmd_args,
            cwd=BASE_DIR,
            env=gradle_env,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            healthy_scripts.append(command)
            return result.stdout
        else:
            unhealthy_scripts.append(command)
            print(f"Error executing: {command}", file=sys.stderr)
            print(f"gradlew error: {result.stderr}", file=sys.stderr)
            return None
    except Exception as e:
        print(f"Exception running gradlew: {e}", file=sys.stderr)
        return None

def process_markdown():
    """Parses README.md, extracts java commands and corresponding sample files."""
    if not os.path.exists(README_PATH):
        print("Error: README.md not found.")
        sys.exit(1)
    
    with open(README_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    sections = []
    # set up each section with commands and corresponding files
    current_section = {"javas": [], "files": []}
    in_section = False
    
    for line in lines:
        # each section that has java commands and corresponding sample files starts with "### "
        if line.startswith("### ") and not in_section:
            current_section = {"javas": [], "files": []}
            in_section = True
            continue

        # sections end with a "[Back to Top]"
        if line.startswith("[Back to Top]") and in_section:
            in_section = False
            if current_section["javas"]:
                sections.append(current_section)
            continue
        
        if in_section:
            # found a java command
            if line.startswith("`./gradlew test "):
                java_match = re.match(r'^`([^`]+)`$', line.strip())
                if java_match:
                    current_section["javas"].append(java_match.group(1))
            
            # all sample files are in the samples directory, so look for that
            file_matches = re.findall(r'`samples/([^`]+)`', line)
            for match in file_matches:
                current_section["files"].append(f"samples/{match}")

    if in_section and current_section["javas"]:
        sections.append(current_section)
    
    return sections

def run_sections(sections):
    """Executes java commands and updates corresponding sample files."""
    for section in sections:
        file_index = 0
        for java_cmd in section["javas"]:
            print(f"Running: {java_cmd}")
            response = execute_java(java_cmd)
            # ignore extra responses if there are more responses in a section than sample files
            if response and file_index < len(section["files"]):
                sample_path = os.path.join(BASE_DIR, section["files"][file_index])
                with open(sample_path, 'w', encoding='utf-8') as f:
                   f.write(response + "\n")
                print(f"Updated: {section['files'][file_index]}")
                file_index += 1

def report_script_health():
    if(unhealthy_scripts):
        print("Healthy scripts (count {}): ".format(len(healthy_scripts))) if healthy_scripts else None
        for script in healthy_scripts:
            print(script)
        print("Unhealthy scripts (count {}):".format(len(unhealthy_scripts)))
        for script in unhealthy_scripts:
            print(script)
    else:
        print("\nAll scripts executed successfully.")

if __name__ == "__main__":
    if(len(sys.argv) > 1):
        print("This script ignores any command line arguments. Usage: python java_check.py")
    print(f"API_URL: {os.environ.get('API_URL') or 'https://api-evsrest.nci.nih.gov'}" + ("" if os.environ.get("API_URL") else " (default; API_URL is not set)"))
    check_java_installation()
    sections = process_markdown()
    run_sections(sections)
    report_script_health()
    # Exit non-zero if any command failed, so make/CI notice
    sys.exit(1 if unhealthy_scripts else 0)
    
