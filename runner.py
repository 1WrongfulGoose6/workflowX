from plugins.mail.plugin import EmailPlugin
import tomllib
    

REGISTRY = {
    "mail": EmailPlugin,
}
def load_workflow(config_path: str):
    
    try:
        with open(config_path, "rb") as f:
            data = tomllib.load(f)
    except Exception as e:
        print(f"Error loading workflow configuration: {e}")
        return

    try:
        print(data["Workflow"])
        return data["steps"]
    except KeyError:
        print("No steps found in the workflow configuration.")
        return

def run_workflow(steps):
    data = None
    for step in steps:
        settings = dict(step)
        name = settings.pop("plugin")
        plugin = REGISTRY[name](settings)
        try:
            plugin.validate()
            data = plugin.run(data)
        finally:
            plugin.cleanup()
    return data

if __name__ == "__main__":
    steps = load_workflow("workflows/workflow.toml")
    print(run_workflow(steps))