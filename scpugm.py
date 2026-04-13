import argparse
import glob
import subprocess
import sys

TEST = False

GOVERNOR_PATH = "/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor"
AVAILABLE_PATH = "/sys/devices/system/cpu/cpu*/cpufreq/scaling_available_governors"


def get_cpu_state():
    governors = []

    gov_files = sorted(glob.glob(GOVERNOR_PATH))

    for i in gov_files:
        if TEST:
            print(i)

        with open(i) as file:
            governors.append(file.read().strip())

            if TEST:
                print(governors[-1])

    if len(set(governors)) != 1:
        print("One or more CPUs do not have the same governor set. Another program is probably controlling them. Continue? [y/N]")
        check = input().strip().lower()
        if check != "y":
            sys.exit()

    return governors[0]

def print_cpu_state():
    cur_gov = get_cpu_state()
    print("Current cpu governor is: " + cur_gov)
    return

def print_available_governors():
    available = []
    av_files = sorted(glob.glob(AVAILABLE_PATH))
    for i in av_files:
        with open(i) as file:
            available.append(file.read().strip())

    if len(set(available)) != 1:
        print("One or more cpus have different available governors.")
        for num, item in enumerate(available):
            print(f"cpu{num}:{"\n".join(item.split())}\n")
    else:
        print(f"\navailable governors:\n{"\n".join(available[0].split())}\n")

def change_cpu_governor(new_gov):
    print(f"Changing governor to {new_gov}.")
    try:
        subprocess.run(["pkexec", "cpupower", "frequency-set", "-g", new_gov], capture_output=True, check=True)
    except Exception:
        print("Something went wrong. Probably you have a Polkit issue. Make sure you are in a graphical interface.")
    return

def toggle_cpu_governor():
    cur_gov = get_cpu_state()
    if cur_gov == "performance":
        change_cpu_governor("powersave")
    elif cur_gov == "powersave":
        change_cpu_governor("performance")
    else:
        print(f"Your cpu governor is currently set to {cur_gov}. This flag only toggles between powersave and performance governors. Please us the -c flag to set a specific governor.")
    return

def get_args():

    parser = argparse.ArgumentParser(description="Tool for managing cpu governor")

    parser.add_argument("-l", "--list", action="store_true", help="List current governor")
    parser.add_argument("-c", "--change", metavar="GOVERNOR", help="Set specific governor")
    parser.add_argument("-t", "--toggle", action="store_true", help="Toggle governor")
    parser.add_argument("-s", "--show", action="store_true", help="shows available governors")

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit()

    return parser.parse_args()





def main():
    args = get_args() #change list toggle show
    get_cpu_state()

    if args.change:
        change_cpu_governor(args.change)
    if args.toggle:
        toggle_cpu_governor()
    if args.list:
        print_cpu_state()
    if args.show:
        print_available_governors()


    return

if __name__ == "__main__":
    main()
