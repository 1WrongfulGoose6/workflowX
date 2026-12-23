import argparse
import sys
 
from runner import run_workflow, load_workflow
 
def build_parser():
    parser = argparse.ArgumentParser(description="WorkflowX CLI")
    parser.add_argument("workflow", help="Path to the workflow TOML file")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser
 
 
def cmd_run(workflow_path, verbose=False):
    if verbose:
        print(f"Running workflow: {workflow_path}")
    steps = load_workflow(workflow_path)
    return run_workflow(steps)
 
def main():
    parser = build_parser()
    args = parser.parse_args()
 
    try:
        cmd_run(args)
    except FileNotFoundError:
        print(f"Workflow file not found: {args.workflow}")
        sys.exit(1)
    except Exception as e:
        print(f"Workflow failed: {e}")
        sys.exit(1)
 