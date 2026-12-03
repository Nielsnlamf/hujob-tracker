import argparse
from datetime import date, timedelta
import sqlite3

from rich.console import Console
from rich.table import Table

from hujob.db import get_conn, find_jobs_by_payment_status

console = Console()

def cmd_prompt(_: argparse.Namespace) -> None:
    return console.log("Command pending, try using 'hujob status' first.")
    return cmd_log(argparse.Namespace)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="habitrack", description="Terminal habit tracker")
    parser.set_defaults(func=cmd_prompt)
    sub = parser.add_subparsers(dest="command", required=False)

    p_status = sub.add_parser("status", help="Show status of all logged jobs")
    p_status.add_argument("--paid", choices=["0", "1", "all"], default="0", help="Find jobs that have been paid [1/0]")
    p_status.set_defaults(func=cmd_status)

    p_log = sub.add_parser("log", help="Log a new job or assignment")
    p_log.add_argument("--type", default="TA", help="What type of job are you logging?")
    p_log.add_argument("--employer", default="Institute", help="Who was the employer for the job?")
    p_log.add_argument("--paid", choices=["0", "1"], default="0", help="Find jobs that have been paid [1/0]")
    p_log.set_defaults(func=cmd_log)
    return parser

def cmd_status(args: argparse.Namespace) -> None:
    console.print("Found status command")
    with get_conn() as conn:
        jobs = find_jobs_by_payment_status(conn, args.paid)
        console.print(len(jobs))

def cmd_log(args: argparse.Namespace) -> bool:
    console.print("Found log command")
    return True

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
