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

def run_gradle(cmd_args):
    """Runs ./gradlew with the given arguments and returns the CompletedProcess."""
    os.makedirs(GRADLE_USER_HOME, exist_ok=True)
    gradle_env = os.environ.copy()
    gradle_env.setdefault("GRADLE_USER_HOME", GRADLE_USER_HOME)

    gradlew = ["./gradlew"]
    if sys.platform == "win32":
        gradlew_bat = os.path.join(BASE_DIR, "gradlew.bat")
        gradle_path = shutil.which("gradle.bat") or shutil.which("gradle.cmd")
        if os.path.exists(gradlew_bat):
            gradlew = [gradlew_bat]
        elif gradle_path:
            gradlew = [gradle_path]
        else:
            gradlew = ["sh", "./gradlew"]

    return subprocess.run(gradlew + cmd_args, cwd=BASE_DIR, env=gradle_env, capture_output=True, text=True)

# A README command: ./gradlew test --tests gov.nih.nci.evs.api.<Class>.<method>
TEST_COMMAND = re.compile(r"^\./gradlew test --tests ([\w.]+)\.(\w+)\.(\w+)$")
# Gradle test log lines: "<Class> > <method>() STANDARD_ERROR|STANDARD_OUT|PASSED|FAILED|SKIPPED"
TEST_EVENT = re.compile(r"^(\w+) > (\w+)\(\) (STANDARD_ERROR|STANDARD_OUT|PASSED|FAILED|SKIPPED)\s*$")

def split_test_output(stdout):
    """Splits Gradle test output into {(class, method): (block of lines, status)}."""
    blocks = {}
    current = None
    for line in stdout.splitlines():
        m = TEST_EVENT.match(line)
        if m:
            current = (m.group(1), m.group(2))
            lines, status = blocks.get(current, ([], None))
            lines.append(line)
            if m.group(3) in ("PASSED", "FAILED", "SKIPPED"):
                status = m.group(3)
            blocks[current] = (lines, status)
        elif current and (line.startswith((" ", "\t")) or not line.strip()):
            blocks[current][0].append(line)
        else:
            current = None
    return {key: ("\n".join(lines).strip() + "\n", status) for key, (lines, status) in blocks.items()}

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
    """Runs the README test commands one Gradle invocation per test class (instead of one per
    command), then splits the output per test and updates the corresponding sample files."""
    # (command, sample file or None) in README order, grouped by test class
    by_class = {}
    for section in sections:
        for index, java_cmd in enumerate(section["javas"]):
            sample = section["files"][index] if index < len(section["files"]) else None
            m = TEST_COMMAND.match(java_cmd)
            if not m:
                print(f"Error executing: {java_cmd} (not a './gradlew test --tests <class>.<method>' command)", file=sys.stderr)
                unhealthy_scripts.append(java_cmd)
                continue
            fq_class = f"{m.group(1)}.{m.group(2)}"
            by_class.setdefault(fq_class, []).append((java_cmd, m.group(2), m.group(3), sample))

    for fq_class, entries in by_class.items():
        tests = sorted({f"{fq_class}.{method}" for _, _, method, _ in entries})
        args = ["test"] + [arg for test in tests for arg in ("--tests", test)]
        print(f"Running: ./gradlew {' '.join(args)}")
        try:
            result = run_gradle(args)
        except Exception as e:
            print(f"Exception running gradlew: {e}", file=sys.stderr)
            unhealthy_scripts.extend(cmd for cmd, _, _, _ in entries)
            continue
        blocks = split_test_output(result.stdout)
        for java_cmd, simple_class, method, sample in entries:
            block, status = blocks.get((simple_class, method), (None, None))
            if status != "PASSED":
                unhealthy_scripts.append(java_cmd)
                print(f"Error executing: {java_cmd} ({status or 'no test result'})", file=sys.stderr)
                if block:
                    print(block, file=sys.stderr)
                continue
            healthy_scripts.append(java_cmd)
            if sample:
                sample_path = os.path.join(BASE_DIR, sample)
                # Keep the sample file's existing line endings (several are checked in with CRLF)
                newline = "\r\n" if os.path.exists(sample_path) and b"\r\n" in open(sample_path, "rb").read() else "\n"
                with open(sample_path, 'w', encoding='utf-8', newline=newline) as f:
                    f.write(block)
                print(f"Updated: {sample}")
        if result.returncode != 0 and not any(cmd in unhealthy_scripts for cmd, _, _, _ in entries):
            # Gradle failed but every test passed (e.g. a build problem after the tests ran)
            print(f"gradlew error: {result.stderr}", file=sys.stderr)
            unhealthy_scripts.extend(cmd for cmd, _, _, _ in entries)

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
    
