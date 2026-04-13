import argparse
import sys



__all__ = ['create_arg_obj']

# CSV must be formatted as follows:
#
# description (on first line)
# short flag, long flag, action type (action, metavar), action target (store_true), help text
def _create_list(arg_file):
	with open(arg_file) as file:
		description = file.readline().rstrip('\n')
		arguments = []
		arguments = [line.strip().split(',') for line in file]
	return description, arguments


def _argument_creator(desc, arg_list):
	argument_parser = argparse.ArgumentParser(description=desc)
	for flag, lflag, act, act_tar, helptxt in arg_list:
		argument_parser.add_argument(f"-{flag}", f"--{lflag}", **{act: act_tar}, help=helptxt)
	return argument_parser.parse_args()


def create_arg_obj(arg_file):
	description, arg_list = _create_list(arg_file)
	arg_obj = _argument_creator(description, arg_list)
	return arg_obj



def main():
	return 1



if __name__ == "__main__":
	main()

