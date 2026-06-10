import argparse
import sys
import os

from pynext.server import start_server
from pynext.builder import build_project

def main():
    parser = argparse.ArgumentParser(
        description="PyNext - Full-Stack Python Framework inspired by Next.js",
        prog="pynext"
    )
    subparsers = parser.add_subparsers(dest="command", help="Commands to execute")

    # 'dev' command
    dev_parser = subparsers.add_parser("dev", help="Start the development server with HMR")
    dev_parser.add_argument("--port", type=int, default=3000, help="Port to run the server on (default: 3000)")
    dev_parser.add_argument("--host", type=str, default="127.0.0.1", help="Host address (default: 127.0.0.1)")

    # 'build' command
    subparsers.add_parser("build", help="Pre-render SSG pages to static HTML in dist/")

    # 'start' command
    start_parser = subparsers.add_parser("start", help="Start the production server")
    start_parser.add_argument("--port", type=int, default=3000, help="Port to run the server on (default: 3000)")
    start_parser.add_argument("--host", type=str, default="127.0.0.1", help="Host address (default: 127.0.0.1)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    workspace_dir = os.getcwd()

    if args.command == "dev":
        start_server(host=args.host, port=args.port, dev_mode=True)
    elif args.command == "build":
        build_project(workspace_dir)
    elif args.command == "start":
        start_server(host=args.host, port=args.port, dev_mode=False)

if __name__ == "__main__":
    main()
