from configparser import ConfigParser
from pathlib import Path

from ..configuration.constants import CONFIG_DEFAULT_VALUE, CONFIG_LOCATION

config: ConfigParser = ConfigParser()

# Verify that the configuration file exists
def check_config_file() -> None:
    config_path: Path = Path(CONFIG_LOCATION)
    if not config_path.is_file():
        config_path.parent.mkdir(parents=True, exist_ok=True)

        config.read_dict(dictionary=CONFIG_DEFAULT_VALUE)
        with open(file=config_path.expanduser(), mode="w") as file:
            config.write(fp=file)

# Get the configuration value
def get_config(section: str, option: str) -> str:
    _ = config.read(Path(CONFIG_LOCATION).expanduser())
    return config[section][option]

# Save the new configuration
def save_config(new_config: dict[str,dict[str,str]]) -> None:
    config.read_dict(dictionary=new_config)

    with open(file=Path(CONFIG_LOCATION), mode="w") as file:
        config.write(fp=file)


def get_path(path: str) -> Path:
    return Path.home() / Path(path)


# if __name__ == '__main__':
# print(get_config('API','token'))
