"""Transform: run dbt with absolute paths, so it works from any folder."""

import os
import subprocess
import sys
from pathlib import Path

DBT = [sys.executable, "-c", "from dbt.cli.main import cli; cli()"]


def dbt_build(dbt_dir: Path, bronze_dir: Path, database: Path) -> bool:
    """Create every model in dependency order and run its tests. False if anything fails."""
    database.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ | {
        "FREIGHT_BRONZE_DIR": bronze_dir.as_posix(),
        "FREIGHT_DB": database.as_posix(),
        "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
    }
    command = [*DBT, "build", "--project-dir", str(dbt_dir), "--profiles-dir", str(dbt_dir)]
    return subprocess.run(command, cwd=dbt_dir, env=env).returncode == 0
