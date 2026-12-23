import os


THEME_DIR = "/themes"
MAX_THEME_SIZE = 16 * 1024
NAME_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789_-"


def is_valid_name(name):
    """Check that a theme name is safe to use as a route and a file name."""
    return 0 < len(name) <= 32 and all(char in NAME_CHARS for char in name)


def compile_theme(source):
    """Execute theme source code and return its run function and optional display name.

    exec is used rather than import so that a theme can be replaced without restarting, and so that a theme's name
    cannot clash with an existing module.
    """
    namespace = {"__name__": "theme"}
    exec(source, namespace)
    run = namespace.get("run")
    if not callable(run):
        raise ValueError("Theme must define: async def run(strip, led_count, get_color)")
    display_name = namespace.get("display_name")
    if display_name is not None and (
        not isinstance(display_name, str) or not display_name.strip()
    ):
        raise ValueError("Theme display_name must be a non-empty string")
    return {"run": run, "display_name": display_name}


def save_theme(name, source):
    """Write a theme to flash, replacing any existing version only once the new one is fully written."""
    try:
        os.mkdir(THEME_DIR)
    except OSError:
        pass  # Already exists; any other problem will be raised by open below

    path = "{}/{}.py".format(THEME_DIR, name)
    temp_path = path + ".tmp"
    with open(temp_path, "w") as file:
        file.write(source)
    os.rename(temp_path, path)


def load_themes():
    """Load all uploaded themes, returning a dictionary of theme name to run function.

    Themes that fail to load are skipped so that they cannot prevent the controller from starting.
    """
    themes = {}
    try:
        filenames = os.listdir(THEME_DIR)
    except OSError:
        return themes

    for filename in sorted(filenames):
        if not filename.endswith(".py"):
            continue
        name = filename[:-3]
        try:
            with open("{}/{}".format(THEME_DIR, filename), "r") as file:
                themes[name] = compile_theme(file.read())
        except Exception as error:
            print("Skipping theme {}: {!r}".format(name, error))
    return themes
