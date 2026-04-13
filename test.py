import argparse
import glob
import subprocess
import sys
from rich.console import Console
from rich.table import Table
import rich.box as box



class SCpuG:
    def __init__(self, core_number):
        self.core_number = core_number
        self.current_governor = ""
        self.available_governors = []

        # THIS IS WRONG, FIX THIS
        self.available_path = f"/sys/devices/system/cpu/cpu{self.core_number}/cpufreq/scaling_available_governors"
        self.governor_path = f"/sys/devices/system/cpu/cpu{self.core_number}/cpufreq/scaling_governor"

        self.get_governor_info()


    def get_governor_info(self):
        governor_list = ""
        with open(self.governor_path) as file:
            self.current_governor = file.read().strip()
        with open(self.available_path) as file:
            governor_list = file.read().strip()
            self.available_governors = governor_list.split()


    def print_current_governor(self):
        table = Table(show_header=False, box=box.ROUNDED)
        if self.current_governor is None:
            table.add_row("Something went wrong when reading your system's governor file.")
        else:
            table.add_row(f"Current governor is: {self.current_governor}.")
        console.print(table)

    def print_available_governors(self):
        table = Table(box=box.ROUNDED)
        table.add_column("Available governors")
        for governor in self.available_governors:
            if governor == self.current_governor:
                table.add_row(f"[green]{governor}[/green]")
            else:
                table.add_row(governor)
        console.print(table)

    def verify_governor(self, gov):
        if gov in self.available_governors:
            return True
        else:
            print(f"{gov} is not a valid governor.")
            sys.exit()

    def set_governor(self, new_gov):
        gov_real = self.verify_governor(new_gov)
        print(f"Changing governor to {new_gov}.")
        try:
            subprocess.run(["pkexec", "cpupower", "frequency-set", "-g", new_gov], capture_output=True, check=True)
        except Exception:
            print("Something went wrong. Probably you have a polkit issue. Make sure you are in a graphical environment.")

        self.get_governor_info()
        self.print_current_governor()

        return

    def toggle_governor(self):
        if self.current_governor == "performance":
            try:
                self.set_governor("powersave")
            except Exception:
                print("Something went wrong.")
        elif self.current_governor == "powersave":
            try:
                self.set_governor("performance")
            except Exception:
                print("Something went wrong.")
        else:
            print(f"Your cpu governor is currently set to {self.current_governor}. If this is schedutil, you probably want to leave it alone. If you want to change this, please use the -a flag to see available governors, then use the -s flag to set one of those.")
        return








def check_governors(print_table, cpu):
    table = Table(box=box.ROUNDED, title="CURRENT GOVENORS")
    table.add_column("core")
    table.add_column("governor")
    expected_governor = cpu[0].current_governor
    for core in cpu:

        if core.current_governor != expected_governor:
            print_table = True
            handle_discrepencies(core.core_number, True)
            table.add_row(f"[on red]{str(core.core_number)}[/on red]", f"[on red]{core.current_governor}[/on red]")
        else:
            table.add_row(f"[green]{str(core.core_number)}[/green]", f"[green]{core.current_governor}[/green]")
    if print_table:
        console.print(table)






def check_available_governors(print_table, cpu):
    expected_governors = cpu[0].available_governors
    for core in cpu:
        table = Table(box=box.ROUNDED, title=f"core{core.core_number}", show_header=False)
        for item in core.available_governors:
            if item == core.current_governor:
                table.add_row(f"[green]{item}[/green]")
            else:
                table.add_row(item)
        if core.available_governors != expected_governors:
            handle_discrepencies(core.core_number, False)

        if print_table:
            console.print(table)




def handle_discrepencies(core, cause):
    print(f"CPU core {core.core_number} ", end="")

    if cause:
        print("has a different governor set than other cores. ", end="")
        user_in = input("Continue? [y/N]")
        if user_in == "y":
            print("I recommend exiting and running with the -v flag.")
            return
        else:
            sys.exit()
    else:
        print("has a different set of governors available from other cores. ")
        user_in = input("Continue? [y/N]")
        if user_in == "y":
            print("I recommend exiting and running with the -v flag.")
            return
        else:
            sys.exit()


def argument_handler():
    argument_parser = argparse.ArgumentParser(description="SCpuG")
    argument_parser.add_argument("-a", "--available", action="store_true", help="Lists available governors")
    argument_parser.add_argument("-c", "--change", metavar="GOVERNOR", help="Sets governor to provided value")
    argument_parser.add_argument("-l", "--list", action="store_true", help="Lists current governor")
    argument_parser.add_argument("-t", "--toggle", action="store_true", help="Toggles governor between powersave and performance states")
    argument_parser.add_argument("-v", "--verbose", action="store_true", help="Prints details of governor checks between CPUs")
    if len(sys.argv) == 1:
        argument_parser.print_help()
        sys.exit()
    return argument_parser.parse_args()



def main():
    arg_holder = argument_handler()

    core_count = len(glob.glob("/sys/devices/system/cpu/cpu[0-9]*"))
    cpu = [SCpuG(i) for i in range(core_count)]




    check_governors(arg_holder.verbose, cpu)
    check_available_governors(arg_holder.verbose, cpu)

    application = cpu[0]

    if arg_holder.available:
        application.print_available_governors()

    if arg_holder.list:
        application.print_current_governor()

    if arg_holder.toggle and not arg_holder.change:
        application.toggle_governor()

    if arg_holder.change and not arg_holder.toggle:
        application.set_governor(arg_holder.change)



if __name__ == "__main__":
    console = Console()
    error_console = Console(stderr=True)
    main()
