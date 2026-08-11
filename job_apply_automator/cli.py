from __future__ import annotations
import argparse
from .core import read_jobs_csv, import_jobs, rank_jobs, generate_application, render_dashboard, write_default_profile


def main(argv=None):
    parser = argparse.ArgumentParser(prog="job-auto", description="Zero-token local job application assistant")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init-profile"); p.add_argument("--out", default="profile.yaml")
    p = sub.add_parser("import"); p.add_argument("csv")
    p = sub.add_parser("rank"); p.add_argument("--top", type=int, default=20)
    p = sub.add_parser("generate"); p.add_argument("--job-id", required=True)
    p = sub.add_parser("dashboard"); p.add_argument("--out", default="dashboard.html")
    args = parser.parse_args(argv)
    if args.cmd == "init-profile":
        print(write_default_profile(args.out))
    elif args.cmd == "import":
        print(f"imported={import_jobs(read_jobs_csv(args.csv))}")
    elif args.cmd == "rank":
        for j in rank_jobs()[:args.top]:
            print(f"{j['score']:>3}  {j['id']}  {j['company']} — {j['title']} [{j['status']}]")
    elif args.cmd == "generate":
        print(generate_application(args.job_id))
    elif args.cmd == "dashboard":
        print(render_dashboard(out=args.out))

if __name__ == "__main__":
    main()
