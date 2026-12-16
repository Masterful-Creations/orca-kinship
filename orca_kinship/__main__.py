import argparse
import json
from .core import inspect_project, run_manifest, validate_manifest

def main():
    parser = argparse.ArgumentParser(prog='orca-kinship', description='Inspect 3MF projects and test offline plate routing.')
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ['inspect', 'plan', 'slice']:
        sub.add_parser(name).add_argument('path')
    recommend = sub.add_parser('recommend', help='Preview balanced layer-height experiments')
    recommend.add_argument('path')
    recommend.add_argument('--plate', type=int, default=1)
    recommend.add_argument('--output', help='Write experiment copies into this directory')
    args = parser.parse_args()
    try:
        if args.command == 'inspect':
            print(json.dumps(inspect_project(args.path), indent=2))
        elif args.command == 'plan':
            print(json.dumps(validate_manifest(args.path), indent=2, default=str))
        elif args.command == 'recommend':
            from .recommend import plan_project, write_experiments
            result = (write_experiments(args.path, args.output, args.plate) if args.output
                      else plan_project(args.path, args.plate))
            print(json.dumps(result, indent=2))
        else:
            print(run_manifest(args.path, print))
    except Exception as exc:
        parser.exit(1, f'Orca Kinship: {exc}\n')

if __name__ == '__main__':
    main()
