import argparse

parser = argparse.ArgumentParser()
parser.add_argument(
    "log_group_name", type=str, default="ALL", nargs="?", help="log group name"
)
parser.add_argument(
    "--log-group",
    dest="log_groups",
    type=str,
    nargs="+",
    help="Log group names",
)

args = parser.parse_args(["--log-group", "A", "B"])
print(f"Cmd: --log-group A B")
print(f"log_group_name: {args.log_group_name}")
print(f"log_groups: {args.log_groups}")

args = parser.parse_args(["A", "--log-group", "B"])
print(f"\nCmd: A --log-group B")
print(f"log_group_name: {args.log_group_name}")
print(f"log_groups: {args.log_groups}")
