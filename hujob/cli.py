import argparse
from datetime import date, datetime, timedelta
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
    p_log.add_argument("--description", default="Basic TA Job", help="What did the job entail?")
    p_log.add_argument("--date", default=None, help="When was the job?")
    p_log.add_argument("--hours", default=3, help="How many hours did you work for?")
    p_log.add_argument("--salary", default=69.00, help="What salary are you expecting?")
    p_log.add_argument("--paid", choices=["0", "1"], default="0", help="Find jobs that have been paid [1/0]")
    p_log.add_argument("--status", default="Work done", help="What is the status of the job payment?")
    p_log.set_defaults(func=cmd_log)

    p_remove = sub.add_parser("remove", help="Remove a job from the database")
    p_remove.add_argument("--id", default=None, help="What job do you want to remove")
    p_remove.set_defaults(func=cmd_remove)
    return parser

def _format_num(value: float | int | None, suffix: str = "") -> str:
    if value is None:
        return "[dim]-[/dim]"
    formatted = f"{value:g}" if isinstance(value, float) else str(value)
    return f"{formatted}{suffix}"


def cmd_status(args: argparse.Namespace) -> None:
    with get_conn() as conn:
        jobs = find_jobs_by_payment_status(conn)
        if not jobs:
            console.print("[yellow]No matching jobs found.[/yellow]")
            return

        table = Table(title="Jobs")
        table.add_column("ID", justify="right", style="dim")
        table.add_column("Date", style="cyan")
        table.add_column("Type", style="bold")
        table.add_column("Employer")
        table.add_column("Status")
        table.add_column("Hours", justify="right")
        table.add_column("Salary", justify="right")
        table.add_column("Paid", justify="center")
        table.add_column("Description", overflow="fold")

        for job in jobs:
            is_paid = bool(job["paid"])
            paid_cell = "[green]Yes[/green]" if is_paid else "[yellow]No[/yellow]"
            desc_cell = job["description"] if job["description"] else "[dim]-[/dim]"

            table.add_row(
                f"#{job['id']}",
                str(job["job_date"]),
                str(job["type"]),
                str(job["employer"]),
                str(job["status"]),
                _format_num(job["hours"], "h"),
                _format_num(job["salary"]),
                paid_cell,
                desc_cell,
            )

        console.print(table)

def cmd_remove(args: argparse.Namespace) -> bool:
    id_arg = args.id
    if not id_arg:
        cmd_status(argparse.Namespace)
        id_arg = input("What ID do you want to remove? ")
    with get_conn() as conn:
        try:
            conn.execute(
                    "DELETE FROM jobs WHERE id == ?", id_arg)
            print("Succesfully deleted job")
            return True
        except Exception as e:
            print(e)
            return False

def cmd_log(args: argparse.Namespace) -> bool:
    """
        Command to log a new job
    """
    # Get the job date
    date_format = "%Y-%m-%d"
    date_arg = args.date

    job_type = args.type
    status = args.status
    paid = args.paid
    hours = args.hours 
    description = args.description
    employer = args.employer
    salary = args.salary


    if not date_arg:
        date_arg = date.today()
        print(date_arg)
    else:
        try:
            date_arg = datetime.strptime(date_arg, date_format).date()
        except Exception as e:
            print("Unfortunately, that dateformat is incompatible. Please use format '%Y-%m-%d' (2004-08-28)")
            return False

    with get_conn() as conn:
        try:
            conn.execute(
                "INSERT INTO jobs (type, status, paid, job_date, hours, description, employer, salary) VALUES (?, ?, ?, ?, ?, ?, ?,?)", (job_type, status, paid, date_arg, hours, description, employer, salary)
            )
        except Exception as e:
            print(e)
            print("Something went wrong when adding the job to the database")
    return True

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
