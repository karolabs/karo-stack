# SPDX-FileCopyrightText: © 2026 hazzuk
#
# SPDX-License-Identifier: AGPL-3.0-only

import logging
from datetime import date
from importlib import resources
from pathlib import Path
from string import Template

log = logging.getLogger(__name__)


def review_repo(config: dict, apply_mode: bool) -> None:
    """Certify repository's contents against defined config values."""

    DOCS_CONFIG_FILE = Path("./zensical.toml")

    COMPOSE_DIR = Path("compose")
    TEMPLATES_DIR = resources.files("karo_custom") / "templates"

    FILE_SPECS = {
        "images": {
            "template": "images.yml",
            "output": "images.yml",
        },
        "group": {
            "template": "group.yml",
            "output": "group.yml",
        },
        "compose": {
            "template": "compose.yml.j2",
            "output": "compose.yml.j2",
        },
        "stack": {
            "template": "stack.yml",
            "output": "stack.yml",
        },
        "group_index": {
            "template": "group-index.md",
            "output": "index.md",
        },
        "stack_index": {
            "template": "stack-index.md",
            "output": "index.md",
        },
    }

    # read bundled templates (e.g. "images.yml": <template text>)
    TEMPLATES = {
        key: (TEMPLATES_DIR / spec["template"]).read_text(encoding="utf-8")
        for key, spec in FILE_SPECS.items()
    }

    # define common template variables
    TEMPLATE_VARS = {
        "year": date.today().year,
        "author": config["author"],
        "license": config["license"],
        "username": config["username"],
    }

    def format_group_stacks(group: str) -> str:
        stacks = config["compose"][group]
        # generate list of stacks as string
        return "\n".join(f"  - {stack}" for stack in stacks)

    def write_file(file: Path, template_key: str) -> bool:
        file_vars = TEMPLATE_VARS.copy()

        # define path-dependant variables
        if template_key in ("compose", "stack", "stack_index"):
            # stack dir
            file_vars.update(
                group=file.parent.parent.name,
                stack=file.parent.name,
            )
        elif template_key in ("group", "group_index"):
            # group dir
            file_vars["group"] = file.parent.name

            if template_key == "group":
                file_vars["stack_list"] = format_group_stacks(file.parent.name)

        # render template
        content = Template(TEMPLATES[template_key]).substitute(file_vars)

        # update existing group file
        if file.is_file() and template_key == "group":
            # read existing file
            existing_content = file.read_text(encoding="utf-8")

            # preserve existing file header
            existing_header, separator, _ = existing_content.partition("\n---\n")
            _, _, template_body = content.partition("\n---\n")

            if not separator:
                raise ValueError(f"Missing YAML document separator in '{file}'")

            content = existing_header + separator + template_body

            # check for difference
            if existing_content == content:
                return False

            # skip write outside apply_mode
            if not apply_mode:
                return True

        file.write_text(content, encoding="utf-8")
        return True

    def action_dir(directory: Path) -> None:
        # check for existing dir
        if directory.is_dir():
            log.debug(f"Found dir  '{directory}'")

        # create new directory
        elif apply_mode:
            directory.mkdir()
            log.debug(f"Created directory '{directory}'")

        else:
            log.debug(f"Missing directory '{directory}'")

    def action_file(directory: Path, template_key: str) -> int:
        file = directory / FILE_SPECS[template_key]["output"]

        # check for existing file
        if file.is_file():
            log.debug(f"Found file '{file}'")

            # update group file
            if template_key == "group":
                changed = write_file(file, template_key)

                if changed:
                    if apply_mode:
                        log.info(f"Updated file '{file}'")
                    else:
                        log.warning(f"Discrepancy with file '{file}'")

                    return 1

                log.debug(f"No difference with file '{file}'")

            return 0

        # create new file
        elif apply_mode:
            write_file(file, template_key)
            log.info(f"Created file '{file}'")

        else:
            log.warning(f"Missing file '{file}'")

        return 1

    log.info("Reviewing repository file structure")

    file_count = 0

    docs_enabled = DOCS_CONFIG_FILE.exists()

    if docs_enabled:
        log.debug(f"Found '{DOCS_CONFIG_FILE}'")
    else:
        log.debug(f"Unable to find '{DOCS_CONFIG_FILE}', docs disabled")

    # COMPOSE/
    log.debug("'compose'")
    action_dir(COMPOSE_DIR)

    file_count += action_file(COMPOSE_DIR, "images")

    # GROUP/
    for stack_group, stacks in config["compose"].items():
        log.debug(f"{stack_group=}")
        stack_group_dir = COMPOSE_DIR / stack_group

        action_dir(stack_group_dir)

        file_count += action_file(stack_group_dir, "group")
        if docs_enabled:
            file_count += action_file(stack_group_dir, "group_index")

        # STACK/
        for stack in stacks:
            log.debug(f"{stack=}")
            stack_dir = stack_group_dir / stack

            action_dir(stack_dir)

            file_count += action_file(stack_dir, "compose")
            file_count += action_file(stack_dir, "stack")
            if docs_enabled:
                file_count += action_file(stack_dir, "stack_index")

    # log summary
    state = "Changed" if apply_mode else "Missing"
    log.info(f"{state} {file_count} file(s)")

    if file_count and not apply_mode:
        log.info("Use '--apply' to create file(s)")
